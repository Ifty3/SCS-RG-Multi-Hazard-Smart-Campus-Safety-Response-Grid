#include <WiFi.h>
#include <HTTPClient.h>
#include <ArduinoJson.h>

// ===== Wi-Fi (Wokwi-তে "Wokwi-GUEST") =====
const char* ssid = "Wokwi-GUEST";
const char* password = "";

// ===== Cloudflare Tunnel URL (http দিয়ে) =====
const char* serverUrl = "http://trunk-although-instead-dependence.trycloudflare.com/api/v1/ingest";

// ===== Server Room-এর API Key =====
const char* apiKey = "server_secret_456";

// ===== পিন ডেফিনিশন (Diagram অনুযায়ী) =====
#define FLAME_PIN   34
#define WATER_PIN   35   // Potentiometer (পানি লেভেল)
#define PIR_PIN     13
#define BUZZER_PIN  25
#define LED_RED     26
#define LED_YELLOW  27
#define LED_GREEN   14
#define RELAY_PIN   32   // Relay control pin

// ===== প্রতি ৫ সেকেন্ডে ডাটা পাঠাবে =====
const unsigned long SEND_INTERVAL = 5000;

void setup() {
  Serial.begin(115200);
  
  // পিন মোড সেটআপ
  pinMode(FLAME_PIN, INPUT);
  pinMode(WATER_PIN, INPUT);
  pinMode(PIR_PIN, INPUT);
  pinMode(BUZZER_PIN, OUTPUT);
  pinMode(LED_RED, OUTPUT);
  pinMode(LED_YELLOW, OUTPUT);
  pinMode(LED_GREEN, OUTPUT);
  pinMode(RELAY_PIN, OUTPUT);

  // সব অ্যাকচুয়েটর বন্ধ (SAFE স্টেট)
  digitalWrite(BUZZER_PIN, LOW);
  digitalWrite(LED_RED, LOW);
  digitalWrite(LED_YELLOW, LOW);
  digitalWrite(LED_GREEN, HIGH);   // সবুজ LED জ্বালাই (SAFE)
  digitalWrite(RELAY_PIN, LOW);    // Relay বন্ধ (পাওয়ার চালু)

  // Wi-Fi কানেক্ট
  WiFi.begin(ssid, password);
  Serial.print("🔄 Server Room Wi-Fi Connecting");
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  Serial.println("\n✅ Server Room Connected! IP: " + WiFi.localIP().toString());
}

void loop() {
  static unsigned long lastSend = 0;
  if (millis() - lastSend >= SEND_INTERVAL) {
    lastSend = millis();
    sendSensorData();
  }
}

void sendSensorData() {
  if (WiFi.status() != WL_CONNECTED) {
    Serial.println("⚠️ Wi-Fi Disconnected!");
    return;
  }

  // ===== ১. সেন্সর রিড =====
  int flame = digitalRead(FLAME_PIN);        // 0 বা 1
  int waterRaw = analogRead(WATER_PIN);      // 0-4095 (Potentiometer)
  int pir = digitalRead(PIR_PIN);            // 0 বা 1

  // waterRaw-কে 0-50 স্কেলে ম্যাপ করছি (ব্যাকএন্ডের ভ্যালিডেশন 0-50)
  int waterMapped = map(waterRaw, 0, 4095, 0, 50);

  // ===== ২. JSON তৈরি =====
  StaticJsonDocument<200> doc;
  doc["zone_id"] = "server_room";
  doc["fire"] = flame;
  doc["gas"] = 0;                    // গ্যাস সেন্সর নেই, তাই ০
  doc["water"] = waterMapped;        // 0-50
  doc["pir"] = pir;

  String jsonString;
  serializeJson(doc, jsonString);

  // ===== ৩. HTTP POST (Cloudflare Tunnel) =====
  HTTPClient http;
  http.begin(serverUrl);
  http.addHeader("Content-Type", "application/json");
  http.addHeader("X-API-Key", apiKey);

  Serial.print("📤 Server Room Sending: ");
  Serial.println(jsonString);

  int httpCode = http.POST(jsonString);

  if (httpCode > 0) {
    String response = http.getString();
    Serial.print("📥 Server Room Response: ");
    Serial.println(response);

    // ===== ৪. রেসপন্স পার্স করে অ্যাকচুয়েটর কন্ট্রোল =====
    StaticJsonDocument<200> resDoc;
    DeserializationError error = deserializeJson(resDoc, response);
    if (!error) {
      String state = resDoc["state"] | "SAFE";
      
      if (state == "CRITICAL") {
        digitalWrite(LED_GREEN, LOW);
        digitalWrite(LED_YELLOW, LOW);
        digitalWrite(LED_RED, HIGH);
        digitalWrite(BUZZER_PIN, HIGH);
        digitalWrite(RELAY_PIN, HIGH);   // পাওয়ার কাট
        Serial.println("🚨 SERVER ROOM CRITICAL: Red LED ON, Buzzer ON, Relay Cut!");
      } 
      else if (state == "WARNING") {
        digitalWrite(LED_GREEN, LOW);
        digitalWrite(LED_RED, LOW);
        digitalWrite(LED_YELLOW, HIGH);
        digitalWrite(BUZZER_PIN, LOW);
        digitalWrite(RELAY_PIN, LOW);
        Serial.println("⚠️ SERVER ROOM WARNING: Yellow LED ON");
      } 
      else { // SAFE
        digitalWrite(LED_GREEN, HIGH);
        digitalWrite(LED_YELLOW, LOW);
        digitalWrite(LED_RED, LOW);
        digitalWrite(BUZZER_PIN, LOW);
        digitalWrite(RELAY_PIN, LOW);
        Serial.println("✅ SERVER ROOM SAFE: All clear");
      }
    }
  } else {
    Serial.print("❌ Server Room HTTP Error: ");
    Serial.println(httpCode);
  }
  http.end();
}