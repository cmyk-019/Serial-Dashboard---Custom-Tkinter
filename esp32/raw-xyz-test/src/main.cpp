#include <Wire.h>
#include "ADXL345RT.h"

#define NUM_ACCEL 2

// alamat ADXL345
ADXL345RT accels[NUM_ACCEL] = {
  ADXL345RT(0x53, 1),
  ADXL345RT(0x1D, 2)
};

void setup() {
  Serial.begin(115200);
  delay(2000);

  // I2C
  Wire.begin(21, 22);
  Wire.setClock(100000);   // lebih stabil buat FIFO + 2 sensor

  // init sensor
  for (int i = 0; i < NUM_ACCEL; i++) {
    accels[i].begin();
    delay(50);

    // buang FIFO awal
    AccelRaw dummy;
    for (int j = 0; j < 10; j++) {
      if (accels[i].fifoEntries() > 0) {
        accels[i].readFIFO(dummy);
      }
      delay(5);
    }
  }

  Serial.println("ax1 ay1 az1 ax2 ay2 az2"); // header (opsional)
}

void loop() {
  AccelRaw last[NUM_ACCEL];
  bool valid[NUM_ACCEL] = {false, false};

  // === BACA FIFO (I2C PARALEL, TANPA PROCESSING) ===
  for (int i = 0; i < NUM_ACCEL; i++) {
    uint8_t n = accels[i].fifoEntries();
    if (n == 0) continue;

    AccelRaw s;
    while (n-- > 0) {
      accels[i].readFIFO(s);   // kosongkan FIFO
    }

    last[i] = s;               // simpan sample terakhir
    valid[i] = true;
  }

  // kalau salah satu sensor belum valid, skip
  if (!(valid[0] && valid[1])) {
    delay(10);
    return;
  }

  // === KIRIM KE SERIAL (BUAT PLOTTER) ===
  Serial.print(last[0].x); Serial.print(" ");
  Serial.print(last[0].y); Serial.print(" ");
  Serial.print(last[0].z); Serial.print(" ");

  Serial.print(last[1].x); Serial.print(" ");
  Serial.print(last[1].y); Serial.print(" ");
  Serial.println(last[1].z);

  delay(10); // ~100 Hz
}
