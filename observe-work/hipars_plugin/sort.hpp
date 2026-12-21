#pragma once
/*
 * Minimal standalone array & bitmask primitives for HiPARS sortParallel.cpp
 * Derived from https://github.com/caps-tum/HiPARS (LGPL-2.1, see LICENSE).
 * Modified 2026-12-21: replaced Eigen/pybind11 headers with lightweight C++20 STL equivalents.
 */

#include <algorithm>
#include <bit>
#include <cmath>
#include <cstdint>
#include <map>
#include <memory>
#include <optional>
#include <sstream>
#include <stdexcept>
#include <utility>
#include <vector>

#include "config.hpp"

#define popcount_archspec std::popcount
#define NUM_THREADS 8

namespace Eigen {
constexpr int Dynamic = -1;
constexpr int RowMajor = 1;

template <typename T, int R = Dynamic, int C = Dynamic, int Opt = RowMajor>
class Array {
    size_t rows_ = 0;
    size_t cols_ = 0;
    std::unique_ptr<T[]> data_;

public:
    Array() = default;
    Array(size_t r, size_t c, T val = T{})
        : rows_(r), cols_(c), data_(std::make_unique<T[]>(r * c)) {
        std::fill_n(data_.get(), r * c, val);
    }
    Array(const Array& o)
        : rows_(o.rows_), cols_(o.cols_), data_(std::make_unique<T[]>(o.rows_ * o.cols_)) {
        std::copy_n(o.data_.get(), rows_ * cols_, data_.get());
    }
    Array& operator=(const Array& o) {
        if (this != &o) {
            rows_ = o.rows_;
            cols_ = o.cols_;
            data_ = std::make_unique<T[]>(rows_ * cols_);
            std::copy_n(o.data_.get(), rows_ * cols_, data_.get());
        }
        return *this;
    }
    Array(Array&&) noexcept = default;
    Array& operator=(Array&&) noexcept = default;

    static Array Constant(size_t r, size_t c, T val) { return Array(r, c, val); }
    T& operator()(size_t r, size_t c) { return data_[r * cols_ + c]; }
    const T& operator()(size_t r, size_t c) const { return data_[r * cols_ + c]; }
    size_t rows() const { return rows_; }
    size_t cols() const { return cols_; }
};

template <typename Arr>
class Ref {
    Arr* ptr_ = nullptr;

public:
    Ref(Arr& a) : ptr_(&a) {}
    auto& operator()(size_t r, size_t c) { return (*ptr_)(r, c); }
    const auto& operator()(size_t r, size_t c) const { return (*ptr_)(r, c); }
    size_t rows() const { return ptr_->rows(); }
    size_t cols() const { return ptr_->cols(); }
};
}  // namespace Eigen

inline double costPerSubMove(double dist) {
    return dist > DOUBLE_EQUIVALENCE_THRESHOLD
               ? (Config::getInstance().moveCostOffsetSubmove +
                  Config::getInstance().moveCostScalingLinear * dist +
                  (Config::getInstance().moveCostScalingSqrt != 0
                       ? Config::getInstance().moveCostScalingSqrt * std::sqrt(dist)
                       : 0))
               : 0;
}

inline bool isInCompZone(int row, int col, size_t compZoneRowStart, size_t compZoneRowEnd,
                         size_t compZoneColStart, size_t compZoneColEnd) {
    return row >= static_cast<int>(compZoneRowStart) && row < static_cast<int>(compZoneRowEnd) &&
           col >= static_cast<int>(compZoneColStart) && col < static_cast<int>(compZoneColEnd);
}

inline size_t roundCoordDown(double coord) {
    return static_cast<size_t>(coord + 0.25);
}

class ArrayAccessor {
public:
    virtual ~ArrayAccessor() = default;
    virtual std::unique_ptr<ArrayAccessor> copy() const = 0;
    virtual void operator=(const ArrayAccessor& other) = 0;
    virtual const bool& operator()(size_t row, size_t col) const = 0;
    virtual bool& operator()(size_t row, size_t col) = 0;
    virtual size_t rows() const = 0;
    virtual size_t cols() const = 0;
};

class RowBitMask {
public:
    std::vector<size_t> indices;
    size_t count;

private:
    uint64_t* bitMask;

public:
    RowBitMask() : indices(), count(0), bitMask(nullptr) {}
    RowBitMask(size_t count, std::optional<size_t> index = std::nullopt)
        : indices(), count(count), bitMask(new uint64_t[this->count / 64 + 1]()) {
        if (index.has_value()) {
            this->indices.push_back(index.value());
        }
    }
    RowBitMask(std::vector<size_t> indices, size_t count, uint64_t* bitMask)
        : indices(std::move(indices)), count(count), bitMask(bitMask) {}
    RowBitMask(RowBitMask&& other) noexcept
        : indices(std::exchange(other.indices, std::vector<size_t>())),
          count(std::exchange(other.count, 0)),
          bitMask(std::exchange(other.bitMask, nullptr)) {}
    RowBitMask(const RowBitMask& other)
        : indices(other.indices), count(other.count), bitMask(new uint64_t[this->count / 64 + 1]()) {
        for (size_t i = 0; i <= this->count / 64; i++) {
            this->bitMask[i] = other.bitMask[i];
        }
    }
    ~RowBitMask() { delete[] this->bitMask; }

    static RowBitMask fromOr(const RowBitMask& l, const RowBitMask& r) {
        size_t c = l.count < r.count ? l.count : r.count;
        uint64_t* bm = new uint64_t[c / 64 + 1];
        for (size_t i = 0; i <= c / 64; i++) bm[i] = l.bitMask[i] | r.bitMask[i];
        std::vector<size_t> idx;
        idx.insert(idx.end(), l.indices.begin(), l.indices.end());
        idx.insert(idx.end(), r.indices.begin(), r.indices.end());
        return RowBitMask(std::move(idx), c, bm);
    }
    static RowBitMask fromAnd(const RowBitMask& l, const RowBitMask& r) {
        size_t c = l.count < r.count ? l.count : r.count;
        uint64_t* bm = new uint64_t[c / 64 + 1];
        for (size_t i = 0; i <= c / 64; i++) bm[i] = l.bitMask[i] & r.bitMask[i];
        std::vector<size_t> idx;
        idx.insert(idx.end(), l.indices.begin(), l.indices.end());
        idx.insert(idx.end(), r.indices.begin(), r.indices.end());
        return RowBitMask(std::move(idx), c, bm);
    }
    void set(size_t index, bool value) {
        if (index >= this->count) throw std::invalid_argument("BitMask index out of bounds");
        if (value)
            this->bitMask[index / 64] |= UINT64_C(1) << (index % 64);
        else
            this->bitMask[index / 64] &= ~(UINT64_C(1) << (index % 64));
    }
    bool operator[](size_t index) const {
        if (index >= this->count) throw std::invalid_argument("BitMask index out of bounds");
        return (this->bitMask[index / 64] & (UINT64_C(1) << (index % 64))) != 0;
    }
    RowBitMask& operator|=(const RowBitMask& other) {
        size_t c = count < other.count ? count : other.count;
        for (size_t i = 0; i <= c / 64; i++) this->bitMask[i] |= other.bitMask[i];
        this->indices.insert(this->indices.end(), other.indices.begin(), other.indices.end());
        return *this;
    }
    RowBitMask& operator&=(const RowBitMask& other) {
        size_t c = count < other.count ? count : other.count;
        for (size_t i = 0; i <= c / 64; i++) this->bitMask[i] &= other.bitMask[i];
        this->indices.insert(this->indices.end(), other.indices.begin(), other.indices.end());
        return *this;
    }
    RowBitMask& operator=(const RowBitMask&) = delete;
    RowBitMask& operator=(RowBitMask&& other) noexcept {
        delete[] this->bitMask;
        this->bitMask = std::exchange(other.bitMask, nullptr);
        this->count = std::exchange(other.count, 0);
        this->indices = std::exchange(other.indices, std::vector<size_t>());
        return *this;
    }
    unsigned int bitsSet() const {
        unsigned int popCount = 0;
        for (size_t i = 0; i <= this->count / 64; i++) {
            popCount += popcount_archspec(this->bitMask[i]);
        }
        return popCount;
    }
};

class CStyle1DArrayAccessor : public ArrayAccessor {
private:
    const bool dataOwned;
    bool* arrayData;
    size_t rowCount, colCount;
    CStyle1DArrayAccessor(const CStyle1DArrayAccessor& other)
        : dataOwned(true),
          arrayData(new bool[other.rowCount * other.colCount]),
          rowCount(other.rowCount),
          colCount(other.colCount) {
        std::copy_n(other.arrayData, rowCount * colCount, arrayData);
    }

public:
    CStyle1DArrayAccessor(bool* array, size_t rows, size_t cols)
        : dataOwned(false), arrayData(array), rowCount(rows), colCount(cols) {}
    std::unique_ptr<ArrayAccessor> copy() const override {
        return std::unique_ptr<CStyle1DArrayAccessor>(new CStyle1DArrayAccessor(*this));
    }
    ~CStyle1DArrayAccessor() override {
        if (dataOwned) delete[] arrayData;
    }
    void operator=(const ArrayAccessor& other) override {
        if (rowCount != other.rows() || colCount != other.cols())
            throw std::invalid_argument("Array size mismatch");
        for (size_t r = 0; r < rowCount; r++)
            for (size_t c = 0; c < colCount; c++)
                arrayData[r * colCount + c] = other(r, c);
    }
    const bool& operator()(size_t row, size_t col) const override {
        return arrayData[row * colCount + col];
    }
    bool& operator()(size_t row, size_t col) override {
        return arrayData[row * colCount + col];
    }
    size_t rows() const override { return rowCount; }
    size_t cols() const override { return colCount; }
};
