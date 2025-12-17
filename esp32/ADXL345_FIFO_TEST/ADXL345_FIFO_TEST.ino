#include <Wire.h>

/* ===================== ADXL345 REGISTER ===================== */
#define ADXL1_ADDR 0x53
#define ADXL2_ADDR 0x1D

#define REG_BW_RATE      0x2C
#define REG_POWER_CTL   0x2D
#define REG_DATA_FORMAT 0x31
#define REG_FIFO_CTL    0x38
#define REG_FIFO_STATUS 0x39
#define REG_DATAX0      0x32

/* ===================== STRUCT DATA ===================== */
typedef struct {
  uint8_t sensor_id;
  int16_t x;
  int16_t y;
  int16_t z;
} AccelSample;

/* ===================== RTOS OBJECT ===================== */
QueueHandle_t accelQueue;

/* ===================== I2C HELPER ===================== */
void writeReg(uint8_t addr, uint8_t reg, uint8_t val) {
  Wire.beginTransmission(addr);
  Wire.write(reg);
  Wire.write(val);
  Wire.endTransmission();
}

uint8_t readReg(uint8_t addr, uint8_t reg) {
  Wire.beginTransmission(addr);
  Wire.write(reg);
  Wire.endTransmission(false);
  Wire.requestFrom(addr, (uint8_t)1);
  return Wire.read();
}

/* ===================== ADXL345 SETUP ===================== */
void setupADXL(uint8_t addr) {
  writeReg(addr, REG_POWER_CTL, 0x08);   // Measure mode
  writeReg(addr, REG_BW_RATE,  0x0E);    // 1600 Hz
  writeReg(addr, REG_DATA_FORMAT, 0x00); // ±2g
  writeReg(addr, REG_FIFO_CTL, 0x9F);    // STREAM + 32 samples
}

/* ===================== FIFO READ ===================== */
void readFIFO(uint8_t addr, uint8_t id) {
  uint8_t entries = readReg(addr, REG_FIFO_STATUS) & 0x3F;
  if (entries == 0) return;

  for (uint8_t i = 0; i < entries; i++) {
    uint8_t buf[6];
    Wire.beginTransmission(addr);
    Wire.write(REG_DATAX0);
    Wire.endTransmission(false);
    Wire.requestFrom(addr, (uint8_t)6);

    for (int j = 0; j < 6; j++) buf[j] = Wire.read();

    AccelSample s;
    s.sensor_id = id;
    s.x = (buf[1] << 8) | buf[0];
    s.y = (buf[3] << 8) | buf[2];
    s.z = (buf[5] << 8) | buf[4];

    xQueueSend(accelQueue, &s, 0);
  }
}

/* ===================== TASK: SENSOR READ ===================== */
void TaskAccelRead(void *pv) {
  TickType_t lastWake = xTaskGetTickCount();

  while (1) {
    readFIFO(ADXL1_ADDR, 1);
    readFIFO(ADXL2_ADDR, 2);
    vTaskDelayUntil(&lastWake, pdMS_TO_TICKS(2)); // 500 Hz
  }
}

/* ===================== TASK: PROCESSING (DUMMY) ===================== */
void TaskProcessing(void *pv) {
  AccelSample s;

  while (1) {
    if (xQueueReceive(accelQueue, &s, portMAX_DELAY)) {
      // ====== TEMPORARY OUTPUT ======
      Serial.print("{\"sensor\":");
      Serial.print(s.sensor_id);
      Serial.print(",\"accel\":{");
      Serial.print("\"x\":");
      Serial.print(s.x);
      Serial.print(",\"y\":");
      Serial.print(s.y);
      Serial.print(",\"z\":");
      Serial.print(s.z);
      Serial.println("}}");
    }
  }
}

/* ===================== SETUP ===================== */
void setup() {
  Serial.begin(115200);
  Wire.begin(21,22);
  Wire.setClock(400000); // Fast I2C

  setupADXL(ADXL1_ADDR);
  setupADXL(ADXL2_ADDR);

  accelQueue = xQueueCreate(512, sizeof(AccelSample));
  if (!accelQueue) {
    Serial.println("Queue create failed!");
    while (1);
  }

  xTaskCreatePinnedToCore(
    TaskAccelRead,
    "AccelRead",
    4096,
    NULL,
    3,    // PRIORITY TERTINGGI
    NULL,
    1
  );

  xTaskCreatePinnedToCore(
    TaskProcessing,
    "Processing",
    4096,
    NULL,
    2,
    NULL,
    1
  );
}

void loop() {
  // kosong — semua pakai FreeRTOS
}
