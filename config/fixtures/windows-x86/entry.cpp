// Header/CRT-free link-control entry, never an application startup replacement.
extern "C" int __cdecl st_fixture_cdecl(int, int);
extern "C" int __stdcall st_fixture_stdcall(int, int);
extern "C" int __fastcall st_fixture_fastcall(int, int);
extern "C" int __cdecl st_fixture_entry() {
  return st_fixture_cdecl(2, 3) + st_fixture_stdcall(5, 7) + st_fixture_fastcall(11, 13);
}
