/*
  Step 5 - Virtual ESP32 validation (paste into Wokwi: https://wokwi.com/projects/new/esp32)

  What it proves:
   1) ESP32 joins Wi-Fi ("Wokwi-GUEST") and talks to Firebase over its REST API.
   2) It READS  control/fan_status + control/fan_speed  and drives a relay + LED.
   3) It WRITES a virtual gas reading to  hardware_test/  (so it never fights the simulator).

  >>> Change DB_URL below to YOUR database URL (no trailing slash). <<<
  Needs the open "test mode" rules from docs/01_FIREBASE_SETUP.md.
*/
#include <WiFi.h>
#include <WiFiClientSecure.h>
#include <HTTPClient.h>

const char* WIFI_SSID = "Wokwi-GUEST";
const char* WIFI_PASS = "";
const String DB_URL   = "https://YOUR-PROJECT-ID-default-rtdb.firebaseio.com";

const int PIN_GAS   = 34;   // gas sensor analog out
const int PIN_RELAY = 26;   // relay module IN
const int PIN_LED   = 27;   // LED (shows fan state)

unsigned long lastPoll = 0;

String httpGet(const String& path) {
  WiFiClientSecure client;
  client.setInsecure();                       // demo only: skip certificate check
  HTTPClient http;
  http.begin(client, DB_URL + path + ".json");
  int code = http.GET();
  String body = (code == 200) ? http.getString() : "";
  http.end();
  body.trim();
  return body;                                // e.g. "true", "false", "100", "null"
}

void httpPut(const String& path, const String& json) {
  WiFiClientSecure client;
  client.setInsecure();
  HTTPClient http;
  http.begin(client, DB_URL + path + ".json");
  http.addHeader("Content-Type", "application/json");
  http.PUT(json);
  http.end();
}

void setup() {
  Serial.begin(115200);
  pinMode(PIN_RELAY, OUTPUT);
  pinMode(PIN_LED, OUTPUT);
  digitalWrite(PIN_RELAY, LOW);
  digitalWrite(PIN_LED, LOW);

  Serial.print("Connecting to Wi-Fi");
  WiFi.begin(WIFI_SSID, WIFI_PASS, 6);
  while (WiFi.status() != WL_CONNECTED) { delay(250); Serial.print("."); }
  Serial.println("\nWi-Fi connected");
}

void loop() {
  if (millis() - lastPoll < 2000) return;     // same 2 s rhythm as the simulator
  lastPoll = millis();

  // 1) write virtual sensor reading
  int gas = analogRead(PIN_GAS);              // 0..4095
  httpPut("/hardware_test", "{\"gas_raw\":" + String(gas) + ",\"source\":\"WOKWI_ESP32\",\"uptime_s\":" + String(millis() / 1000) + "}");

  // 2) read the AI's decision
  String fan = httpGet("/control/fan_status");
  String spd = httpGet("/control/fan_speed");
  bool fanOn = (fan == "true");

  digitalWrite(PIN_RELAY, fanOn ? HIGH : LOW);
  digitalWrite(PIN_LED,   fanOn ? HIGH : LOW);

  Serial.printf("gas=%d  fan_status=%s  fan_speed=%s  -> relay %s\n",
                gas, fan.c_str(), spd.c_str(), fanOn ? "CLOSED (ON)" : "OPEN (OFF)");
}
