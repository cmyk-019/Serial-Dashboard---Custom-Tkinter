#pragma once
#include <Arduino.h>
#include <Wire.h>

typedef struct {
    uint8_t sensor_id;
    int16_t x;
    int16_t y;
    int16_t z;
} AccelRaw;

class ADXL345RT {
public:
    ADXL345RT(uint8_t addr, uint8_t id);

    bool begin(TwoWire &w = Wire);
    uint8_t fifoEntries();
    bool readFIFO(AccelRaw &out);

    uint8_t id() const { return _id; }

private:
    uint8_t _addr;
    uint8_t _id;
    TwoWire *_wire;

    void writeReg(uint8_t reg, uint8_t val);
    uint8_t readReg(uint8_t reg);
};
