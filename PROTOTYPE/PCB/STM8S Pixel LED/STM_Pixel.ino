// STM_Pixel: 4x WS2812B on STM8S003F3P (Sduino / SDCC), F_CPU = 16 MHz
// LED data: PC3 (PC_ODR @ 0x500A, bit 3)   Button: PB4 (active LOW, external pull-up)
//
// Button
//   short press        -> next mode
//   double press       -> lamp OFF (any press while off wakes it, same mode)
//   hold (> 0.5 s)     -> ramp brightness; each new hold goes the opposite way
//
// Modes (14)
//   0..11  solid colors (same color on all LEDs)
//   12     rainbow spread across the 4 LEDs, slowly moving
//   13     slow continuous color shift (same color on all LEDs)
//
// Mode and brightness are saved to data EEPROM 3 s after the last change and
// restored at power-up. The lamp always powers up ON (off state is not saved).

#define NUM_LEDS    4
#define LED_PIN     PC3
#define BTN_PIN     PB4
#define PC_ODR_REG  (*(volatile uint8_t *)0x500A)
#define PC3_MASK    ((uint8_t)(1 << 3))

#define NUM_COLORS   12
#define MODE_RAINBOW 12
#define MODE_SHIFT   13
#define NUM_MODES    14

// ---- tuning ---------------------------------------------------------------
#define FRAME_MS                20   // one frame = 20 ms (~50 fps)
#define LONG_PRESS_FRAMES       25   // 25 frames = 0.5 s to start brightness ramp
#define DOUBLE_PRESS_FRAMES     15   // max gap between two taps = 0.3 s (0 = disable double-press off)
#define SAVE_DELAY_FRAMES      150   // save to EEPROM 3 s after the last change (max 255)
#define RAMP_STEP                2   // brightness-level change per frame while held
#define LEVEL_MIN               30   // dimmest (night-lamp level)
#define LEVEL_MAX              255   // brightest
#define RAINBOW_FRAMES_PER_STEP  2   // rainbow: 1 hue step per 2 frames (~10 s / cycle)
#define SHIFT_FRAMES_PER_STEP    8   // shift:   1 hue step per 8 frames (~41 s / cycle)
// ---------------------------------------------------------------------------

// STM8S003F3 data EEPROM: 128 bytes at 0x4000, unlocked via FLASH_DUKR
#define EE_BYTE(n)  (*(volatile uint8_t *)(0x4000 + (n)))
#define EE_IAPSR    (*(volatile uint8_t *)0x505F)
#define EE_DUKR     (*(volatile uint8_t *)0x5064)
#define EE_MAGIC    0xA5

static const uint8_t palette[NUM_COLORS][3] = {
  {255,   0,   0},  //  0 Red
  {255,  50,   0},  //  1 Orange
  {255, 170,   0},  //  2 Yellow
  {120, 255,   0},  //  3 Lime
  {  0, 255,   0},  //  4 Green
  {  0, 255,  90},  //  5 Spring green
  {  0, 255, 255},  //  6 Cyan
  {  0, 100, 255},  //  7 Sky blue
  {  0,   0, 255},  //  8 Blue
  {110,   0, 255},  //  9 Violet
  {255,   0, 180},  // 10 Pink / magenta
  {255, 140,  40}   // 11 Warm white
};

typedef struct {
  uint8_t r;
  uint8_t g;
  uint8_t b;
} RGB;

RGB strip[NUM_LEDS];

uint8_t mode       = MODE_RAINBOW;  // power-on mode (until a saved one is loaded)
uint8_t level      = 128;           // user brightness 30..255 (gain ~ level^2/256, so 128 -> 64)
uint8_t gain       = 64;
uint8_t isOff      = 0;             // 1 = lamp off (double press)
uint8_t rampDir    = 1;             // 1 = brighter, 0 = dimmer (flips after every ramp)
uint8_t rampActive = 0;
uint8_t holdFrames = 0;
uint8_t consumed   = 0;             // this press was already used (wake / double-press off)
uint8_t tapWindow  = 0;             // frames left to count a second tap
uint8_t saveArmed  = 0;
uint8_t saveTimer  = 0;
uint8_t hueOffset  = 0;             // rainbow position
uint8_t shiftHue   = 0;             // color-shift position
uint8_t rbTick     = 0;
uint8_t shTick     = 0;

// Sends one byte to the WS2812B chain, MSB first. Byte arrives in register A
// (SDCC STM8 calling convention). Clobbers A and X.
//
// Hand-counted for F_CPU = 16 MHz (62.5 ns per cycle), 20 cycles (1.25 us) per bit:
//   bit 0: high  6 cycles (0.375 us), low 14 cycles (0.875 us)
//   bit 1: high 12 cycles (0.750 us), low  8 cycles (0.500 us)
// Written in asm on purpose: a C "nop" helper costs CALL+RET (8 cycles) on top
// of the nops, which makes every bit look like a 1.
// Only 1 cycle of jitter is tolerated; keep interrupts off while calling it.
static void ws2812_send_byte(uint8_t byteVal) __naked {
  (void)byteVal;
  __asm
    ldw   x, #8
  00001$:
    sll   a
    bset  0x500a, #3
    jrc   00002$
    nop
    nop
    nop
    nop
    bres  0x500a, #3
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    decw  x
    jrne  00001$
    ret
  00002$:
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    bres  0x500a, #3
    nop
    nop
    nop
    decw  x
    jrne  00001$
    ret
  __endasm;
}

void pushStripToPC3(void) {
  uint8_t i;
  __asm__("sim\n");

  for (i = 0; i < NUM_LEDS; i++) {
    // WS2812B expects Green, Red, Blue order
    ws2812_send_byte(strip[i].g);
    ws2812_send_byte(strip[i].r);
    ws2812_send_byte(strip[i].b);
  }

  __asm__("rim\n");

  PC_ODR_REG &= (uint8_t)(~PC3_MASK);
  delayMicroseconds(80);
}

static void wheel_rgb(uint8_t pos, uint8_t *r, uint8_t *g, uint8_t *b) {
  pos = (uint8_t)(255 - pos);
  if (pos < 85) {
    *r = (uint8_t)(255 - pos * 3);
    *g = 0;
    *b = (uint8_t)(pos * 3);
  } else if (pos < 170) {
    pos = (uint8_t)(pos - 85);
    *r = 0;
    *g = (uint8_t)(pos * 3);
    *b = (uint8_t)(255 - pos * 3);
  } else {
    pos = (uint8_t)(pos - 170);
    *r = (uint8_t)(pos * 3);
    *g = (uint8_t)(255 - pos * 3);
    *b = 0;
  }
}

// val * (gain+1) / 256: gain 255 returns val unchanged
static uint8_t scale8(uint8_t val) {
  return (uint8_t)(((uint16_t)val * ((uint16_t)gain + 1)) >> 8);
}

static void updateGain(void) {
  gain = (uint8_t)((((uint16_t)level * (uint16_t)level) + 255) >> 8);   // level 255 -> gain 255
}

static void setAll(uint8_t r, uint8_t g, uint8_t b) {
  uint8_t i;
  uint8_t sr = scale8(r);
  uint8_t sg = scale8(g);
  uint8_t sb = scale8(b);
  for (i = 0; i < NUM_LEDS; i++) {
    strip[i].r = sr;
    strip[i].g = sg;
    strip[i].b = sb;
  }
}

static void showRainbow(void) {
  uint8_t i;
  for (i = 0; i < NUM_LEDS; i++) {
    uint8_t raw_r = 0, raw_g = 0, raw_b = 0;
    uint8_t pixelHue = (uint8_t)(hueOffset + (i * (256 / NUM_LEDS)));
    wheel_rgb(pixelHue, &raw_r, &raw_g, &raw_b);
    strip[i].r = scale8(raw_r);
    strip[i].g = scale8(raw_g);
    strip[i].b = scale8(raw_b);
  }
}

// ---- EEPROM settings --------------------------------------------------------
// Layout: [0]=magic  [1]=mode  [2]=level  [3]=magic^mode^level
// A byte is only written when it differs, which keeps wear to a minimum.
static void eeWrite(uint8_t addr, uint8_t val) {
  uint16_t t;
  if (EE_BYTE(addr) == val) return;

  EE_DUKR = 0xAE;                               // unlock data EEPROM
  EE_DUKR = 0x56;
  t = 60000;
  while (!(EE_IAPSR & 0x08) && --t) { }         // wait for DUL
  if (!(EE_IAPSR & 0x08)) return;               // unlock failed: give up

  EE_BYTE(addr) = val;
  t = 60000;
  while (!(EE_IAPSR & 0x04) && --t) { }         // wait for EOP (write done)
  EE_IAPSR &= (uint8_t)~0x08;                   // lock again
}

static void saveSettings(void) {
  eeWrite(1, mode);
  eeWrite(2, level);
  eeWrite(3, (uint8_t)(EE_MAGIC ^ mode ^ level));
  eeWrite(0, EE_MAGIC);
}

static void loadSettings(void) {
  uint8_t m = EE_BYTE(1);
  uint8_t l = EE_BYTE(2);
  if (EE_BYTE(0) == EE_MAGIC &&
      EE_BYTE(3) == (uint8_t)(EE_MAGIC ^ m ^ l) &&
      m < NUM_MODES && l >= LEVEL_MIN) {
    mode = m;
    level = l;
  }
}

static void markDirty(void) {
  saveArmed = 1;
  saveTimer = SAVE_DELAY_FRAMES;
}

// ---- button -------------------------------------------------------------------
// Called once per frame. Needs 2 consecutive frames (40 ms) to change state.
static uint8_t readButton(void) {
  static uint8_t state = 0;
  static uint8_t cnt = 0;
  uint8_t raw = (digitalRead(BTN_PIN) == LOW) ? 1 : 0;
  if (raw != state) {
    cnt++;
    if (cnt >= 2) {
      state = raw;
      cnt = 0;
    }
  } else {
    cnt = 0;
  }
  return state;
}

static void handleButton(void) {
  if (tapWindow > 0) tapWindow--;

  if (readButton()) {
    if (holdFrames < 255) holdFrames++;

    if (holdFrames == 1) {                      // press just started
      if (isOff) {                              // any press wakes the lamp
        isOff = 0;
        consumed = 1;
      } else if (tapWindow > 0) {               // second tap: undo its mode step, go off
        mode = (mode == 0) ? (NUM_MODES - 1) : (uint8_t)(mode - 1);
        isOff = 1;
        tapWindow = 0;
        consumed = 1;
        markDirty();
      }
    }

    if (!consumed) {
      if (holdFrames == LONG_PRESS_FRAMES) {    // long press begins
        rampActive = 1;
        if (level >= LEVEL_MAX) rampDir = 0;    // at the limit: go the other way
        else if (level <= LEVEL_MIN) rampDir = 1;
      }

      if (rampActive) {
        if (rampDir) {
          level = (level > (LEVEL_MAX - RAMP_STEP)) ? LEVEL_MAX : (uint8_t)(level + RAMP_STEP);
        } else {
          level = (level < (LEVEL_MIN + RAMP_STEP)) ? LEVEL_MIN : (uint8_t)(level - RAMP_STEP);
        }
        updateGain();
        markDirty();
      }
    }
  } else {
    if (holdFrames > 0 && !consumed) {          // just released
      if (rampActive) {
        rampDir ^= 1;                           // next hold goes the opposite way
      } else {
        mode++;                                 // short press: next mode
        if (mode >= NUM_MODES) mode = 0;
        tapWindow = DOUBLE_PRESS_FRAMES;
        markDirty();
      }
    }
    holdFrames = 0;
    rampActive = 0;
    consumed = 0;
  }
}

void setup(void) {
  pinMode(LED_PIN, OUTPUT);
  PC_ODR_REG &= (uint8_t)(~PC3_MASK);
  pinMode(BTN_PIN, INPUT);
  loadSettings();
  updateGain();
}

void loop(void) {
  handleButton();

  if (isOff) {
    setAll(0, 0, 0);
  } else if (mode < NUM_COLORS) {
    setAll(palette[mode][0], palette[mode][1], palette[mode][2]);
  } else if (mode == MODE_RAINBOW) {
    rbTick++;
    if (rbTick >= RAINBOW_FRAMES_PER_STEP) {
      rbTick = 0;
      hueOffset++;
    }
    showRainbow();
  } else {
    uint8_t r = 0, g = 0, b = 0;
    shTick++;
    if (shTick >= SHIFT_FRAMES_PER_STEP) {
      shTick = 0;
      shiftHue++;
    }
    wheel_rgb(shiftHue, &r, &g, &b);
    setAll(r, g, b);
  }

  pushStripToPC3();

  if (saveArmed) {                              // save after settings stay unchanged for a while
    if (saveTimer > 0) {
      saveTimer--;
    } else {
      saveSettings();                           // EEPROM write stalls the CPU a few ms: harmless here
      saveArmed = 0;
    }
  }

  delay(FRAME_MS);
}