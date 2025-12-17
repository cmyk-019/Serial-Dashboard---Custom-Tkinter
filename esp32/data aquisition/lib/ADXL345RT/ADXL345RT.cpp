#include "ADXL345RT.h"

/* ===== Register ===== */
#define REG_BW_RATE      0x2C
#define REG_POWER_CTL   0x2D
#define REG_DATA_FORMAT 0x31
#define REG_FIFO_CTL    0x38
#define REG_FIFO_STATUS 0x39
#define REG_DATAX0      0x32

ADXL345RT::ADXL345RT(uint8_t addr, uint8_t id)
: _addr(addr), _id(id), _wire(nullptr) {}

bool ADXL345RT::begin(TwoWire &w) {
    _wire = &w;

    writeReg(REG_POWER_CTL, 0x08);              // Measure
    writeReg(REG_BW_RATE,  0x0E);               // 1600 Hz
    writeReg(REG_DATA_FORMAT, 0x00);            // ±2g
    writeReg(REG_FIFO_CTL, 0x9F);               // STREAM + 32

    delay(10);
    return true;
}

uint8_t ADXL345RT::fifoEntries() {
    return readReg(REG_FIFO_STATUS) & 0x3F;
}

bool ADXL345RT::readFIFO(AccelRaw &out) {
    if (!_wire) return false;

    _wire->beginTransmission(_addr);
    _wire->write(REG_DATAX0);
    if(_wire->endTransmission(false) != 0) return false;

    uint8_t n = _wire->requestFrom(_addr, (uint8_t)6, (uint8_t)true);
    if (n != 6) return false;

    uint8_t b[6];
    for (int i = 0; i < 6; i++) b[i] = _wire->read();

    out.x = (int16_t)((b[1] << 8) | b[0]);
    out.y = (int16_t)((b[3] << 8) | b[2]);
    out.z = (int16_t)((b[5] << 8) | b[4]);

    return true;
}

void ADXL345RT::writeReg(uint8_t reg, uint8_t val) {
    _wire->beginTransmission(_addr);
    _wire->write(reg);
    _wire->write(val);
    _wire->endTransmission();
}

uint8_t ADXL345RT::readReg(uint8_t reg) {
    _wire->beginTransmission(_addr);
    _wire->write(reg);
    if(_wire->endTransmission(false) != 0) return 0;

    uint8_t n = _wire->requestFrom(_addr, (uint8_t)1, (uint8_t)true);
    if (n != 1) return 0;
    
    return _wire->read();
}
