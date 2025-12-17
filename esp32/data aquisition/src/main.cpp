#include <ArduinoJson.h>
#include <Wire.h>
#include "ADXL345RT.h"

#define NUM_ACCEL 2
#define NUM_TEMP  2

// ADXL345
ADXL345RT accels[NUM_ACCEL] = { ADXL345RT(0x53, 1), ADXL345RT(0x1D, 2) };

// LM35 pins
const int tempPins[NUM_TEMP] = {2, 4};

SemaphoreHandle_t i2cMutex;
SemaphoreHandle_t dataMutex;
const int jmlhSuhu = NUM_TEMP;
const int jmlhGetar = NUM_ACCEL;

float suhuGlobal[NUM_TEMP];
float getarGlobal[NUM_ACCEL][3];
float rawGlobal[NUM_ACCEL][3];

void taskSuhu(void *pvParameters)
{
    for(;;)
    {
        float lokalSuhu[NUM_TEMP];
        for (int i = 0; i < jmlhSuhu; i++)
        {   
            int sum = 0;
            for(int j = 0; j<20; j++){
                sum += analogRead(tempPins[i]);
                delayMicroseconds(200);
            }
            float raw = sum / 20.0; 
            float voltage = raw * (5 / 4095.0); // vreff / ADC 12-bit
            float tempC = voltage * 100.0;       // LM35: 10mV/°C
            
            tempC = roundf(tempC * 100)/100.0;

            lokalSuhu[i] = tempC;
        } 

        xSemaphoreTake(dataMutex, portMAX_DELAY);

        for (int i = 0; i < jmlhSuhu; i++) suhuGlobal[i] = lokalSuhu[i];

        xSemaphoreGive(dataMutex);
        vTaskDelay(500 / portTICK_PERIOD_MS);
    }
}

void taskGetar(void *pvParameters)
{
    vTaskDelay(2000 / portTICK_PERIOD_MS);
    const float alpha = 0.9; // smoothing factor untuk gravitasi
    float gravity[NUM_ACCEL][3]; // simpan gravitasi estimasi tiap sensor
    AccelRaw lokal[NUM_ACCEL];
    bool valid[NUM_ACCEL];
    
    // ambil rata-rata awal grafitasi
    for(int k = 0; k < NUM_ACCEL; k++)
    {
        AccelRaw s; 
        float gx=0, gy=0, gz=0;
        for(int n = 0; n < 50; n++)
        {
            xSemaphoreTake(i2cMutex, portMAX_DELAY);
            if(accels[k].fifoEntries()>0) accels[k].readFIFO(s);
            xSemaphoreGive(i2cMutex);
            gx += s.x; gy += s.y; gz += s.z;
            delay(10);
        }
        gravity[k][0] = gx/50;
        gravity[k][1] = gy/50;
        gravity[k][2] = gz/50;
    }
    for(;;)
    {
        // baca sensor adxl345
        for (int i = 0; i < jmlhGetar; i++)
        {
            valid[i] = false;
            uint8_t n = accels[i].fifoEntries();

            if(n==0) continue;

            AccelRaw s;
            while (n-- > 0){
                xSemaphoreTake(i2cMutex, portMAX_DELAY);
                accels[i].readFIFO(s);
                xSemaphoreGive(i2cMutex);
            }

            lokal[i] = s;
            valid[i] = true;
            rawGlobal[i][0] = s.x;
            rawGlobal[i][1] = s.y;
            rawGlobal[i][2] = s.z;
        }

        xSemaphoreTake(dataMutex, portMAX_DELAY);

        // simpan data ke var global 
        for (int i = 0; i < jmlhGetar; i++)
        {
            if (!valid[i]) continue;

            // --- High-pass filter untuk gravitasi ---
            gravity[i][0] = alpha * gravity[i][0] + (1 - alpha) * lokal[i].x;
            gravity[i][1] = alpha * gravity[i][1] + (1 - alpha) * lokal[i].y;
            gravity[i][2] = alpha * gravity[i][2] + (1 - alpha) * lokal[i].z;

            // kurangi gravitasi → hanya akselerasi dinamis
            getarGlobal[i][0] = lokal[i].x - gravity[i][0];
            getarGlobal[i][1] = lokal[i].y - gravity[i][1];
            getarGlobal[i][2] = lokal[i].z - gravity[i][2];
        }

        xSemaphoreGive(dataMutex);

        vTaskDelay(50 / portTICK_PERIOD_MS); // delay sesuai sampling rate
    }
}


void taskSerial (void *pvParameters)
{
    vTaskDelay(2000 / portTICK_PERIOD_MS);
    for(;;)
    {
        StaticJsonDocument<512> doc;
        doc.clear();

        xSemaphoreTake(dataMutex, portMAX_DELAY);
        for (int i = 0; i < jmlhSuhu; i++) doc["suhu"][i] = suhuGlobal[i];
        for (int i = 0; i < jmlhGetar; i++)
        {
            doc["getar"][i]["x"] = getarGlobal[i][0];
            doc["getar"][i]["y"] = getarGlobal[i][1];
            doc["getar"][i]["z"] = getarGlobal[i][2];
        }
        xSemaphoreGive(dataMutex);

        char buffer[512];
        serializeJson(doc, buffer, sizeof(buffer));
        Serial.println(buffer);
        vTaskDelay(1000 / portTICK_PERIOD_MS);
    }
}

// void taskPlotXYZ(void *pvParameters)
// {
    
//     vTaskDelay(3000 / portTICK_PERIOD_MS); // tunggu sistem stabil

//     for (;;)
//     {
//         float x1, y1, z1, x2, y2, z2;

//         xSemaphoreTake(dataMutex, portMAX_DELAY);

//         x1 = rawGlobal[0][0];   x2 = rawGlobal[1][0];
//         y1 = rawGlobal[0][1];   y2 = rawGlobal[1][1];
//         z1 = rawGlobal[0][2];   z2 = rawGlobal[1][2];

//         Serial.print(x1); Serial.print(" ");   // x_sen1
//         Serial.print(y1); Serial.print(" ");   // y_sen1
//         Serial.print(z1); Serial.print(" ");   // z_sen1

//         Serial.print(x2); Serial.print(" ");   // x_sen2
//         Serial.print(y2); Serial.print(" ");   // y_sen2
//         Serial.println(z2);                    // z_sen2

//         xSemaphoreGive(dataMutex);

//         vTaskDelay(20 / portTICK_PERIOD_MS); // ~50 Hz
//     }
// }


void setup() {
  Serial.begin(115200);
  Wire.begin(21,22);
  Wire.setClock(80000);
  
  for(int i=0;i<NUM_ACCEL;i++){
    accels[i].begin();
    delay(50);          // beri waktu jeda agar sensor stabil

    // buang beberapa smple awal
    AccelRaw dummy;
    while(accels[i].fifoEntries()>0) accels[i].readFIFO(dummy);
  } 
  i2cMutex = xSemaphoreCreateMutex();
  dataMutex = xSemaphoreCreateMutex();
  
  xTaskCreate(taskSuhu, "taskSuhu", 4096, NULL, 2, NULL);
  xTaskCreate(taskGetar, "taskGetar", 4096, NULL, 1, NULL);
  xTaskCreate(taskSerial, "taskSerial", 8192, NULL, 1, NULL);       // send data to python dashboard
//   xTaskCreate(taskPlotXYZ, "taskPlotXYZ", 4096, NULL, 1, NULL);     // raw plotter arduino ide
}

void loop() {
 
}
