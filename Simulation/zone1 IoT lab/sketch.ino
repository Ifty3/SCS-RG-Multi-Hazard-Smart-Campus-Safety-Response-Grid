#include <WiFi.h>
#include <HTTPClient.h>
#include <ArduinoJson.h>

const char* ssid = "Wokwi-GUEST";
const char* password = "";

// URL বসান
const char* serverUrl = "http://trunk-although-instead-dependence.trycloudflare.com/api/v1/ingest";
const char* apiKey = "iot_secret_123";

#define FLAME_PIN   34
#define GAS_PIN     35
#define PIR_PIN     13
#define BUZZER_PIN  25
#define LED_RED     26
#define LED_YELLOW  27
#define LED_GREEN   14
#define RELAY_PIN   32

void setup() {
  Serial.begin(115200);
  pinMode(FLAME_PIN, INPUT);
  pinMode(GAS_PIN, INPUT);
  pinMode(PIR_PIN, INPUT);
  pinMode(BUZZER_PIN, OUTPUT);
  pinMode(LED_RED, OUTPUT);
  pinMode(LED_YELLOW, OUTPUT);
  pinMode(LED_GREEN, OUTPUT);
  pinMode(RELAY_PIN, OUTPUT);

  digitalWrite(BUZZER_PIN, LOW);
  digitalWrite(LED_RED, LOW);
  digitalWrite(LED_YELLOW, LOW);
  digitalWrite(LED_GREEN, HIGH);
  digitalWrite(RELAY_PIN, LOW);

  WiFi.begin(ssid, password);
  Serial.print("Connecting WiFi");
  while (WiFi.status() != WL_CONNECTED) { delay(500); Serial.print("."); }
  Serial.println("\n✅ WiFi Connected!");
}

void loop() {
  if (WiFi.status() == WL_CONNECTED) {
    int flame = digitalRead(FLAME_PIN);
    int gasRaw = map(analogRead(GAS_PIN), 0, 4095, 0, 1000);  // 🔥 0-1000 স্কেলে
    int pir = digitalRead(PIR_PIN);

    StaticJsonDocument<200> doc;
    doc["zone_id"] = "iot_lab";
    doc["fire"] = flame;
    doc["gas"] = gasRaw;
    doc["water"] = 0;
    doc["pir"] = pir;

    String jsonString;
    serializeJson(doc, jsonString);

    HTTPClient http;
    http.begin(serverUrl);
    http.addHeader("Content-Type", "application/json");
    http.addHeader("X-API-Key", apiKey);

    Serial.print("📤 Sending: ");
    Serial.println(jsonString);

    int httpCode = http.POST(jsonString);

    if (httpCode > 0) {
      String response = http.getString();
      Serial.print("✅ Response: ");
      Serial.println(response);

      // 🔥 রেসপন্স পার্স করে স্টেট চেক
      StaticJsonDocument<200> resDoc;
      DeserializationError error = deserializeJson(resDoc, response);
      if (!error) {
        String state = resDoc["state"] | "SAFE";
        if (state == "CRITICAL") {
          digitalWrite(LED_GREEN, LOW);
          digitalWrite(LED_YELLOW, LOW);
          digitalWrite(LED_RED, HIGH);
          digitalWrite(BUZZER_PIN, HIGH);
          digitalWrite(RELAY_PIN, HIGH);
          Serial.println("🚨 CRITICAL!");
        } else if (state == "WARNING") {
          digitalWrite(LED_GREEN, LOW);
          digitalWrite(LED_RED, LOW);
          digitalWrite(LED_YELLOW, HIGH);
          digitalWrite(BUZZER_PIN, LOW);
          digitalWrite(RELAY_PIN, LOW);
          Serial.println("⚠️ WARNING!");
        } else {
          digitalWrite(LED_GREEN, HIGH);
          digitalWrite(LED_YELLOW, LOW);
          digitalWrite(LED_RED, LOW);
          digitalWrite(BUZZER_PIN, LOW);
          digitalWrite(RELAY_PIN, LOW);
          Serial.println("✅ SAFE");
        }
      }
    } else {
      Serial.print("❌ HTTP Error: ");
      Serial.println(httpCode);
    }
    http.end();
  }
  delay(5000);
}