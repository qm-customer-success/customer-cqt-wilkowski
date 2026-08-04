#include <opnic/opnic.hpp>
#include <numeric> // for std::reduce
#include <vector> // for std::vector
#include <chrono> // for time measurement

#define INCOMING_STREAM_ID 1
#define OUTGOING_STREAM_ID 1
#define BUFFER_SIZE 100 

struct MyPacket {
    qm::Value<int, 1> data;  

    QM_DECLARE_PACKET(MyPacket, data);
};

using incoming_stream = qm::IncomingStream<MyPacket, BUFFER_SIZE, qm::StreamType::CPU>;
using outgoing_stream = qm::OutgoingStream<MyPacket, BUFFER_SIZE, qm::StreamType::CPU>;

int main(){
    const int ITERATIONS = 1000;

    const auto my_incoming_stream = qm::initialize_stream<incoming_stream>(INCOMING_STREAM_ID);
    const auto my_outgoing_stream = qm::initialize_stream<outgoing_stream>(OUTGOING_STREAM_ID);
    
    MyPacket pkt;
    std::chrono::high_resolution_clock::time_point start, end;
    double total_time;

    printf("CPU latency test. Streams initialized, waiting for QOP\n");
    qm::sync();

    start = std::chrono::high_resolution_clock::now();

    for (int i = 0; i < ITERATIONS; i++) {
        my_incoming_stream->wait_for_packets(1);
        my_incoming_stream->get(0, pkt);
        pkt.data[0] = pkt.data[0] + 1;
        my_outgoing_stream->send(pkt);
    }
    
    end = std::chrono::high_resolution_clock::now();

    total_time = 1.0*(std::chrono::duration_cast<std::chrono::nanoseconds>(end - start).count()) / ITERATIONS;
    printf("average latency: %.3f [ns]\n", total_time);
}

