// ESP-01 (ESP8266): DYP L06 sensor on GPIO 0 (SDA) and 2 (SCL); HX711 on GPIO 3 (RX, DT) and 1 (TX, SCK).
// TX and RX are HX711 pins, so there's no serial port: readings and calibration are on a web page, and updates go
// over Wi-Fi (Arduino IDE: Tools > Port > the network port "lpg"). Home Assistant reads http://lpg.local/state (JSON).
// Board: "Generic ESP8266 Module", Flash size "1MB (FS:none OTA:~502KB)".
// Libraries: "HX711 Arduino Library" by Bogdan Necula.
#include <ESP8266WiFi.h>
#include <ESP8266WebServer.h>
#include <ArduinoOTA.h>
#include <EEPROM.h>
#include <Wire.h>
#include "HX711.h"

const char *WIFI_NAME = "your-wifi";
const char *WIFI_PASSWORD = "your-password";
const char *UPDATE_PASSWORD = "choose-one";   // the Arduino IDE asks for it when you upload over Wi-Fi
const bool WEIGH = true;          // false without the HX711 and load cells
const float GAS_KG = 14.2;        // gas in a full domestic cylinder
const uint8_t L06 = 0x74;         // the sensor's I2C address

ESP8266WebServer web(80);
HX711 scale;

struct Saved { uint32_t mark; long zero; float perKg; float fullKg; } saved;
const uint32_t MARK = 0x4C504731;  // tells a saved calibration from blank flash

int levelMm = -1;                  // liquid height, -1 until the sensor answers
int misses = 3;                    // readings in a row with no echo: the sensor only hears one through a seated cylinder
float kg = 0;                      // on the platform
bool measuring = false;
unsigned long levelAt = 0, weighAt = 0;

void save() { EEPROM.put(0, saved); EEPROM.commit(); }

// Starts a measurement, then reads it 800 ms later, without stopping the web page meanwhile.
void pollLevel() {
  if (!measuring && millis() - levelAt >= 2000) {
    Wire.beginTransmission(L06);
    Wire.write(0x10); Wire.write(0xB0);       // measure (filtered)
    measuring = Wire.endTransmission() == 0;
    if (!measuring) { levelMm = -1; if (misses < 3) misses++; }
    levelAt = millis();
  } else if (measuring && millis() - levelAt >= 800) {
    measuring = false;
    Wire.beginTransmission(L06);
    Wire.write(0x02);                         // distance register
    Wire.endTransmission(false);
    if (Wire.requestFrom(L06, (uint8_t)2) != 2) { levelMm = -1; if (misses < 3) misses++; return; }
    int high = Wire.read();                   // high byte first
    int low = Wire.read();
    levelMm = (high << 8) | low;
    if (levelMm > 0) misses = 0;
    else if (misses < 3) misses++;
  }
}

// Seated: the sensor hears the liquid through the cylinder's bottom (one missed reading is allowed), and with the load
// cells, something of 5 kg or more is on the platform. An empty cylinder gives no echo, so it shows as not seated.
bool seated() { return misses < 3 && (!WEIGH || kg >= 5); }

void pollWeight() {
  if (!WEIGH || millis() - weighAt < 2000 || !scale.is_ready()) return;
  weighAt = millis();
  kg = scale.get_units(5);
  if (kg < 5) saved.fullKg = 0;               // nothing on the platform
  else if (kg > saved.fullKg + 5) {           // a new cylinder went on
    saved.fullKg = kg;
    save();
  }
}

void showPage() {
  String s = F("<!doctype html><meta name=viewport content='width=device-width'><meta http-equiv=refresh content=5>"
               "<title>LPG</title><body style='font:18px system-ui;margin:24px'><h1>LPG</h1>");
  s += F("<p>Cylinder: <b>"); s += seated() ? F("seated") : F("not seated"); s += F("</b></p>");
  s += F("<p>Liquid height: <b>");
  if (levelMm < 0) s += F("no reading");
  else { s += levelMm; s += F(" mm"); }
  s += F("</b></p>");
  if (WEIGH) {
    s += F("<p>On the platform: <b>"); s += String(kg, 2); s += F(" kg</b>");
    if (saved.fullKg > 0) { s += F("<br>Gas left: <b>"); s += String(GAS_KG - (saved.fullKg - kg), 2); s += F(" kg</b>"); }
    s += F("</p><h2>Calibrate</h2>"
           "<form method=post action=/zero><button>Zero</button> with nothing on the platform</form><br>"
           "<form method=post action=/known><input name=kg size=5 value=5> kg on it now "
           "<button>Calibrate</button></form>");
  }
  web.send(200, "text/html", s);
}

// For Home Assistant: {"seated":true,"level_mm":412,"kg":28.4,"gas_kg":11.3}, null where there's no value
void showState() {
  String s = F("{\"seated\":"); s += seated() ? F("true") : F("false");
  s += F(",\"level_mm\":"); s += levelMm > 0 ? String(levelMm) : String(F("null"));
  if (WEIGH) {
    s += F(",\"kg\":"); s += String(kg, 2);
    s += F(",\"gas_kg\":"); s += saved.fullKg > 0 ? String(GAS_KG - (saved.fullKg - kg), 2) : String(F("null"));
  }
  s += '}';
  web.send(200, "application/json", s);
}

void backToPage() { web.sendHeader("Location", "/"); web.send(303); }

void setup() {
  // no Serial.begin(): GPIO 1 and 3 belong to the HX711
  Wire.begin(0, 2);                           // SDA, SCL
  Wire.setClockStretchLimit(1500);            // let the sensor hold the clock while it's busy
  EEPROM.begin(sizeof(Saved));
  EEPROM.get(0, saved);
  if (saved.mark != MARK) saved = { MARK, 0, 1.0f, 0 };
  if (WEIGH) {
    scale.begin(3, 1);                        // DT, SCK
    scale.set_offset(saved.zero);
    scale.set_scale(saved.perKg);
  }
  WiFi.mode(WIFI_STA);
  WiFi.hostname("lpg");
  WiFi.begin(WIFI_NAME, WIFI_PASSWORD);
  ArduinoOTA.setHostname("lpg");
  ArduinoOTA.setPassword(UPDATE_PASSWORD);
  ArduinoOTA.begin();
  web.on("/", showPage);
  web.on("/state", showState);
  if (WEIGH) web.on("/zero", HTTP_POST, [] {
    scale.tare(20);
    saved.zero = scale.get_offset();
    save(); backToPage();
  });
  if (WEIGH) web.on("/known", HTTP_POST, [] {
    float known = web.arg("kg").toFloat();
    if (known > 0) {
      scale.set_scale(scale.get_value(20) / known);
      saved.perKg = scale.get_scale();
      save();
    }
    backToPage();
  });
  web.begin();
}

void loop() {
  ArduinoOTA.handle();
  web.handleClient();
  pollLevel();
  pollWeight();
}
