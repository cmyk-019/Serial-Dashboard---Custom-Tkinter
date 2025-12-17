#include <ArduinoJson.h>
#define suhu 2
#define getar 2


SemaphoreHandle_t dataMutex;
const int jmlhSuhu = suhu;
const int jmlhGetar = getar;

float suhuGlobal[suhu];
float getarGlobal[getar][3];

void taskSuhu(void *pvParameters)
{
  for(;;)
  {
    float lokalSuhu[suhu];
    for (int i = 0; i < jmlhSuhu; i++) lokalSuhu[i] = random(250, 400)/10.0;

    xSemaphoreTake(dataMutex, portMAX_DELAY);

    for (int i = 0; i < jmlhSuhu; i++)
    {
      suhuGlobal[i] = lokalSuhu[i];
    }
    xSemaphoreGive (dataMutex);
    vTaskDelay(1200 / portTICK_PERIOD_MS);
  }
}

void taskGetar(void *pvParameters)
{
  for(;;)
  {
    float lokalGetar[getar][3];

    for (int i = 0; i < jmlhGetar; i++){
      for(int j = 0; j < 3; j++){
        lokalGetar[i][j] = random(0, 2000)/1000.0;
      }
    }
    xSemaphoreTake(dataMutex, portMAX_DELAY);
    
    for (int i = 0; i < jmlhGetar; i++){
      for (int j = 0; j < 3; j++){
        getarGlobal[i][j] = lokalGetar[i][j];
      }
    }
          
    xSemaphoreGive (dataMutex);
    vTaskDelay(1000 / portTICK_PERIOD_MS);
  }
}

void taskSerial(void *pvParameters)
{
  for(;;)
  {
    StaticJsonDocument<256> doc;
    doc.clear();

    xSemaphoreTake(dataMutex, portMAX_DELAY);
    for (int i = 0; i < jmlhSuhu; i++) doc["suhu"][i] = suhuGlobal[i];
    for (int i = 0; i < jmlhGetar; i++){
      doc["getar"][i]["x"] = getarGlobal[i][0];
      doc["getar"][i]["y"] = getarGlobal[i][1];
      doc["getar"][i]["z"] = getarGlobal[i][2];
    }
    xSemaphoreGive(dataMutex);

    char buffer[512];
    serializeJson(doc, buffer, sizeof(buffer));
    Serial.println(buffer);
    vTaskDelay(20 / portTICK_PERIOD_MS);
    vTaskDelay(2000 / portTICK_PERIOD_MS);
  }
}
void setup() {
  // put your setup code here, to run once:
  Serial.begin(115200);
  Serial.println("========\n");
  dataMutex = xSemaphoreCreateMutex();

  xTaskCreate(taskSuhu, "taskSuhu", 4096, NULL, 2, NULL);
  xTaskCreate(taskGetar, "taskGetaran", 4096, NULL, 1, NULL);
  xTaskCreate(taskSerial, "taskSerial", 8192, NULL, 1, NULL);
}

void loop() {
  // put your main code here, to run repeatedly:

}
