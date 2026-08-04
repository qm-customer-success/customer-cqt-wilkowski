#include <opnic/opnic.hpp>
#include <stdint.h>

#define INCOMING_STREAM_ID 1
#define OUTGOING_STREAM_ID 1

#define BUFFER_SIZE 1 // in units of packets
#define ITERATIONS 100000 // number of iterations for the test

struct MyPacket {
    qm::Value<int, 1> data;  

    QM_DECLARE_PACKET(MyPacket, data);
};

using InStream = qm::IncomingStream<MyPacket, BUFFER_SIZE, qm::StreamType::GPU>;
using OutStream = qm::OutgoingStream<MyPacket, BUFFER_SIZE, qm::StreamType::GPU>;


__global__ void run_latency_test(InStream* in_stream, OutStream* out_stream, uint64_t * elapsed) {

    MyPacket pkt;
    uint64_t start, end;
    auto block = cooperative_groups::this_thread_block();
    // wait for a 'go' packet from the OPX, this will start the latency test
    in_stream->wait_for_packets(block, 1); 
    
    start = clock64();

    for (int i = 0; i < ITERATIONS; i++) {
        out_stream->send_lockless(pkt); 
        in_stream->wait_for_packets(block, 1);
        in_stream->get(0, pkt);
    }

    end = clock64();
    *elapsed = end - start;
}

int main() {

    uint64_t * elapsed_d;
    uint64_t * elapsed_h;

    if (!geteuid() == 0) {
        printf("Please run as root. Aborting\n");
        return -1;
    }

    auto in_stream = qm::initialize_stream<InStream>(INCOMING_STREAM_ID);
    auto out_stream = qm::initialize_stream<OutStream>(OUTGOING_STREAM_ID);

    cudaMalloc(&elapsed_d, sizeof(uint64_t));
    cudaMallocHost(&elapsed_h, sizeof(uint64_t));

    printf("GPU latency test. Streams initialized, waiting for QOP\n");
    qm::sync();

    // Start the kernel function on the GPU.
    run_latency_test<<<1, 1>>>(in_stream.get(), out_stream.get(), elapsed_d);

    // wait for the kernel to finish
    cudaDeviceSynchronize();

    // check for errors
    cudaError_t err = cudaGetLastError();
    if (err != cudaSuccess) {
        std::cerr << "CUDA error: " << cudaGetErrorString(err) << std::endl;
        cudaFree(elapsed_d);
        cudaFreeHost(elapsed_h);
        return 1;
    }

    cudaMemcpy(elapsed_h, elapsed_d, sizeof(uint64_t), cudaMemcpyDeviceToHost);

    // Calculate clock frequency for conversion to time
    int clockRate;
    cudaDeviceGetAttribute(&clockRate, cudaDevAttrClockRate, 0);

    // Convert cycles to us
    double us_per_clock = 1000.0 / clockRate;
    double total_kernel_us = (*elapsed_h) * us_per_clock;
    double average_latency = total_kernel_us / (ITERATIONS);

    printf("average latency: %.3f [us]\n", average_latency);

    cudaFree(elapsed_d);
    cudaFreeHost(elapsed_h);
    
    return 0;
}

