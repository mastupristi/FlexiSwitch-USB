// SPDX-License-Identifier: MIT
// Copyright (c) 2025 Mastupristi Circuitry
// FlexiSwitch-USB firmware: see firmware/LICENSE.

#include <Arduino.h>
#include <limits.h>

#define LED_PIN PA1

#define CURRENT_SNS PA7
#define OVERRIDE PB1
/* ~FLT of U2 (overcurrent or overtemperature) through the optocoupler U6,
   pull-up R17: low = fault */
#define FAULT_PIN PA0
#define FAULT_DEBOUNCE_ms 20


#define ADC_BIT     12
#define ADC_FULL_SCALE    ((1<<ADC_BIT)-1)
#define OVRD_MARGIN_PERCENT 20

#define OVRD_LOW_THR  (0 + (ADC_FULL_SCALE*OVRD_MARGIN_PERCENT)/100)
#define OVRD_HI_THR   (ADC_FULL_SCALE - (ADC_FULL_SCALE*OVRD_MARGIN_PERCENT)/100)

#define PRINT_PERIOD_ms 500

static signed long zero_value;

typedef enum states
{
  turned_off,
  turned_on,
}states_t;

static states_t st;

typedef enum override
{
  ovrd_no_ovrd,
  ovrd_on,
  ovrd_off,
}override_t;

static bool snsPrintEnabled;
static bool faultActive;

/* Reads ~FAULT. A new level counts after FAULT_DEBOUNCE_ms without
   changes. Returns true when faultActive changes. */
static bool updateFault()
{
  static bool lastRaw = false;
  static unsigned long since = 0;
  bool raw = (LOW == digitalRead(FAULT_PIN));
  unsigned long now = millis();

  if(raw != lastRaw)
  {
    lastRaw = raw;
    since = now;
    return false;
  }
  if((raw != faultActive) && ((now - since) >= FAULT_DEBOUNCE_ms))
  {
    faultActive = raw;
    return true;
  }
  return false;
}

static void printFault(bool active)
{
  Serial.println(active ? F("Fault: overcurrent or overtemperature on the port")
                        : F("Fault cleared"));
}

static override_t overridestate()
{
  int raw = analogRead(OVERRIDE);
  if(raw > OVRD_HI_THR){
    return ovrd_off;
  }
  else if(raw < OVRD_LOW_THR){
    return ovrd_on;
  }
  return ovrd_no_ovrd;
}

static signed long getCurrent()
{
  /* filter state in hundredths of mA: in mA the integer division of the
     filter would leave an error of up to 24 mA */
  static signed long filterState = LONG_MIN;

  signed long raw = (signed long)analogRead(CURRENT_SNS) - zero_value;

  /* mA = raw * 3300 mV / ADC_FULL_SCALE / 0.264 mV/mA. In 64 bits:
     3300 * 1000 * raw overflows 32 bits above about 650 counts (2 A) */
  signed long current = (signed long)(-(3300LL * 1000 * raw) / (ADC_FULL_SCALE * 264L));

  if(LONG_MIN == filterState)
  {
    filterState = current * 100;
  }
  else
  {
    /* exponential average: 4 % of the new sample, 96 % of the old value */
    filterState = (current * 100 * 4 + filterState * 96) / 100;
  }
  return filterState / 100;
}

void setup() {
  pinMode(LED_PIN, OUTPUT);
  pinMode(FAULT_PIN, INPUT);
  faultActive = false;
  Serial.begin(115200);
  analogReadResolution(12);
  zero_value = analogRead(CURRENT_SNS);
  zero_value += analogRead(CURRENT_SNS);
  zero_value += analogRead(CURRENT_SNS);
  zero_value += analogRead(CURRENT_SNS);
  zero_value /= 4;
  st = turned_off;
  digitalWrite(LED_PIN, LOW);
  snsPrintEnabled = false;
}

static void printWelcomeMessage()
{
  Serial.println(F("FlexiSwitch."));
  Serial.println(F("Press:"));
  Serial.println(F("- '1' to enable the usb switch"));
  Serial.println(F("- 'q' to disable the usb switch"));
  Serial.println(F("- 'e' to enable usb current logging (in mA)"));
  Serial.println(F("- 'd' to disable usb current logging"));
  Serial.println(F("A fault of the port is printed when it starts and when it ends."));
}

static void printState(states_t st, override_t ovrd)
{
  Serial.print(F("Turned "));
  Serial.print(turned_off == st ? F("off"): F("on"));
  Serial.println(ovrd_no_ovrd == ovrd ? F("") : F(" due to override"));
}

void loop()
{
  static bool lastSerialState = false;
  bool serialState = Serial.dtr();
  override_t ovrd;
  states_t nextState = st;
  int c = -1;
  ovrd = overridestate();
  bool faultChanged = updateFault();

  if (serialState != lastSerialState) {
    if (serialState) {
      while (Serial.availableForWrite() < 32);
      delay(50);
      printWelcomeMessage();
      printState(st, ovrd);
      if(faultActive)
      {
        printFault(true);
      }
      faultChanged = false;   /* already printed */
      snsPrintEnabled = false;
    }
    lastSerialState = serialState;
  }

  if(serialState)
  {
    if (Serial.available()) {
      c = Serial.read();
    }
  }

  switch(ovrd)
  {
    case ovrd_on:
      nextState = turned_on;
      break;
    case ovrd_off:
      nextState = turned_off;
      break;
    case ovrd_no_ovrd:
      switch(c)
      {
        case '1':
          nextState = turned_on;
          break;
        case 'q':
          nextState = turned_off;
          break;
        default:
          break;
      }
      break;
  }

  /* change state state */
  if(st != nextState)
  {
    switch (nextState) {
    case turned_off:
      digitalWrite(LED_PIN, LOW);
      break;
    case turned_on:
      digitalWrite(LED_PIN, HIGH);
      break;
    }
    st = nextState;
    if(serialState)
    {
      printState(st, ovrd);
    }
  }

  if(faultChanged && serialState)
  {
    printFault(faultActive);
  }

  signed long current = getCurrent();

  if(serialState)
  {
    /* current sense prints */
    if('e' == c)
    {
      snsPrintEnabled = true;
    }
    else if('d' == c)
    {
      snsPrintEnabled = false;
    }

    if(true == snsPrintEnabled)
    {
      static unsigned long lastPrint = 0;
      unsigned long now = millis();
      if((now - lastPrint) >= PRINT_PERIOD_ms)
      {
        lastPrint = now;
        Serial.println(current); // 3 cifre decimali
      }
    }
  }
}
