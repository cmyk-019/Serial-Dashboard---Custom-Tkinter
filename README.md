# Motor Health Monitoring (ESP32)

Draft repository untuk proyek monitoring kondisi motor listrik menggunakan **ESP32**, **sensor getaran ADXL345**, dan **sensor suhu LM35**.

<img width="902" height="932" alt="image" src="https://github.com/user-attachments/assets/2dec032b-b07c-4114-b277-e277cb0b878b" /><img width="902" height="932" alt="image (1)" src="https://github.com/user-attachments/assets/1a1e7882-98e4-471a-b670-018adc816ee2" />


## Overview
Sistem ini digunakan untuk memantau:
- Getaran motor (vibrasi)
- Suhu motor

Data getaran dianalisis di domain waktu dan frekuensi (FFT) untuk melihat indikasi ketidaknormalan motor.

## Hardware
- ESP32 
- ADXL345 (Accelerometer, I2C)
- LM35 (Temperature Sensor, Analog)
- Motor listrik

## Software
- Arduino IDE / PlatformIO
- Library:
  - `Wire.h`
  - `ADXL345RT.h`
- Offline processing:
  - Python (NumPy)
  - MATLAB (opsional)

## Features
- Pembacaan getaran sumbu X, Y, Z
- Pembacaan suhu motor
- Pengolahan sinyal dasar:
  - Mean
  - RMS
  - Peak
  - Crest Factor
- Analisis FFT untuk frekuensi dominan

## Notes
- Parameter sampling dan FFT masih dapat berubah
- Digunakan untuk keperluan akademik
