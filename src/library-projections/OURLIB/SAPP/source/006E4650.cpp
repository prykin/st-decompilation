#include "st/generated.hpp"
// LIBRARY_OURLIB_SAPP; reference only
#line 1 "recovery/ST.exe/libraries/OURLIB/SAPP/breakpoint_view/machine/functions/006E4650/decomp.c"

/* Recovered from embedded debug metadata:
   E:\Ourlib\Sapp.cpp
   AppClassTy::AddSystem

   Statically linked library function [OURLIB_SAPP].
   Evidence: E:\Ourlib\Sapp.cpp
   Implementation is intentionally excluded from the LLM decompilation corpus. */

int __thiscall st::fn_006E4650(AppClassTy *this,int *param_1,int param_2)

{
  AppClassTy *this_00;
  int iVar1;
  AnonShape_006E45C0_FB272364 *pAVar2;
  int iVar3;
  InternalExceptionFrame local_78;
  undefined1 local_34 [12];
  undefined4 local_28;
  undefined4 local_24;
  undefined4 local_14;
  int *local_10;
  undefined4 local_c;
  AppClassTy *local_8;

  local_78.previous = g_currentExceptionFrame;
  g_currentExceptionFrame = &local_78;
  local_8 = this;
  iVar1 = st::fn_0072D7F0(local_78.jumpBuffer,0);
  this_00 = local_8;
  if (iVar1 != 0) {
    g_currentExceptionFrame = local_78.previous;
    iVar3 = st::fn_006AD4D0("E:\\Ourlib\\Sapp.cpp",0x1e9,0,iVar1,DAT_007a4ccc,
                               "AppClassTy::AddSystem Error !");
    if (iVar3 != 0) {
      STLibraryBreakpoint();
    }
    st::fn_006A5E40(iVar1,0,"E:\\Ourlib\\Sapp.cpp",0x1ea);
    return iVar1;
  }
  if (((param_2 != 0) &&
      (iVar1 = st::fn_006E44E0(local_8,param_1[5]), iVar1 != 0)) &&
     (iVar1 = st::fn_006AD4D0("E:\\Ourlib\\Sapp.cpp",0x1cf,0,0,
                                 "AppClassTy::AddSystem Warning ! Two system with Id = %d",param_1[5]),
     iVar1 != 0)) {
    STLibraryBreakpoint();
  }
  pAVar2 = st::fn_006E45A0(this_00,param_1[5]);
  if (pAVar2 == (AnonShape_006E45C0_FB272364 *)0x0) {
    param_1[7] = 0;
    local_14 = 1;
    local_10 = param_1;
    local_c = 0;
    st::fn_006AE1C0((DArrayTy *)this_00->field_0010,&local_14);
    local_28 = 0xf;
    local_24 = 8;
    iVar1 = (**(code **)(*param_1 + 0x18))(local_34);
    if (iVar1 == 0) {
      g_currentExceptionFrame = local_78.previous;
      return 0;
    }
    iVar3 = 0x1e6;
  }
  else {
    if (*(int *)pAVar2 == 1) {
      g_currentExceptionFrame = local_78.previous;
      return 0;
    }
    *(undefined4 *)pAVar2 = 1;
    if (pAVar2->field_0008 != (DArrayTy *)0x0) {
      st::fn_006E45C0(pAVar2);
    }
    local_28 = 0xf;
    local_24 = 8;
    iVar1 = (**(code **)(*param_1 + 0x18))(local_34);
    if (iVar1 == 0) {
      g_currentExceptionFrame = local_78.previous;
      return 0;
    }
    iVar3 = 0x1db;
  }
  st::fn_006A5E40(iVar1,g_overwriteContext_007ED77C,"E:\\Ourlib\\Sapp.cpp",iVar3);
  g_currentExceptionFrame = local_78.previous;
  return 0;
}
