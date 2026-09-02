#include "st/generated.hpp"
// LIBRARY_OURLIB_SAPP; reference only
#line 1 "decomp/ST.exe/libraries/OURLIB/SAPP/functions/006E4FC0/decomp.c"

/* Recovered from embedded debug metadata:
   E:\Ourlib\Sapp.cpp
   AppClassTy::RunApp

   Statically linked library function [OURLIB_SAPP].
   Evidence: E:\Ourlib\Sapp.cpp
   Implementation is intentionally excluded from the LLM decompilation corpus. */

WPARAM __thiscall st::fn_006E4FC0(AppClassTy *this)

{
  code *pcVar1;
  AppClassTy *this_00;
  WPARAM WVar2;
  BOOL BVar3;
  DWORD DVar4;
  int iVar5;
  InternalExceptionFrame local_6c;
  tagMSG local_28;
  AppClassTy *local_c;
  int local_8;

  local_8 = 0;
  local_6c.previous = g_currentExceptionFrame;
  g_currentExceptionFrame = &local_6c;
  local_c = this;
  WVar2 = st::fn_0072D7F0(local_6c.jumpBuffer,0);
  this_00 = local_c;
  if (WVar2 == 0) {
    while (local_8 == 0) {
      BVar3 = st::external_00000085(&local_28,(HWND)0x0,0,0,1);
      if (BVar3 == 0) {
        if ((DAT_00856d7c == 0) || (DAT_00856d74 != 0)) {
          st::external_00000082(0x13);
          if (this_00->field_0020 == 0) {
            DVar4 = st::external_000000DA();
            iVar5 = (this_00->field_0034 - DVar4) + STLibraryRead<int, 0x18>(*this_00);
            if ((0 < iVar5) && (*(int *)(this_00->field_002C + 0xc) == 0)) {
              (*this_00->vtable->vfunc_10)((short)iVar5);
            }
            if ((-1 < iVar5) || (iVar5 <= -((int)this_00->field_0034 / 2))) {
              iVar5 = 0;
            }
            DVar4 = st::external_000000DA();
            STLibraryView<DWORD, 0x18>(*this_00) = DVar4 + iVar5;
            local_28.wParam = st::fn_006E4EE0((int *)this_00);
          }
        }
        else {
          st::external_000000A1();
        }
      }
      else {
        if (local_28.message == 0x12) {
          local_8 = 1;
        }
        st::external_00000083(&local_28);
        st::external_00000084(&local_28);
      }
      if (this_00->field_001C != 0) {
        (*this_00->vtable->DoneApp)(this_00);
        st::external_0000007E(0);
        this_00->field_001C = 0;
        this_00->field_0020 = 1;
      }
    }
    g_currentExceptionFrame = local_6c.previous;
    return local_28.wParam;
  }
  g_currentExceptionFrame = local_6c.previous;
  iVar5 = st::fn_006AD4D0("E:\\Ourlib\\Sapp.cpp",0x336,0,WVar2,DAT_007a4ccc,
                             "AppClassTy::RunApp Error !");
  if (iVar5 == 0) {
    (*local_c->vtable->vfunc_08)(local_c);
    st::fn_006A5E40(WVar2,0,"E:\\Ourlib\\Sapp.cpp",0x338);
    return WVar2;
  }
  pcVar1 = (code *)swi(3);
  WVar2 = (*pcVar1)();
  return WVar2;
}
