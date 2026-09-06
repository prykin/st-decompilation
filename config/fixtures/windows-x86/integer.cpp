// Toolchain fixtures only. These symbols are never game/library providers.
#pragma pack(push, 1)
struct PackedFixture {
  unsigned char tag;
  unsigned int word;
};
#pragma pack(pop)
static_assert(sizeof(void *) == 4 && sizeof(long) == 4 && sizeof(wchar_t) == 2);
static_assert(sizeof(PackedFixture) == 5 && __builtin_offsetof(PackedFixture, word) == 1);

extern "C" int __cdecl st_fixture_cdecl(int a, int b) { return a + b; }
extern "C" int __stdcall st_fixture_stdcall(int a, int b) { return a + b; }
extern "C" unsigned int __thiscall st_fixture_thiscall(PackedFixture *self, unsigned int value) {
  return self->word + value;
}
extern "C" int __fastcall st_fixture_fastcall(int a, int b) { return a + b; }
