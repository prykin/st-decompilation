// Compiled and disassembled in the SDK-free control, not falsely linked to a
// fake __fltused/CRT definition. The full /MT SDK control must resolve the CRT.
extern "C" double __cdecl st_fixture_x87(double value) { return value + 1.5; }
extern "C" unsigned char __cdecl st_fixture_byte(unsigned int value) {
  return static_cast<unsigned char>(value);
}
extern "C" unsigned short __cdecl st_fixture_word(unsigned int value) {
  return static_cast<unsigned short>(value);
}
