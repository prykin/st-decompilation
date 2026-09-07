#include "st/generated.hpp"
// LIBRARY_OURLIB_SAPP; reference only
#line 1 "recovery/ST.exe/libraries/OURLIB/SAPP/breakpoint_view/machine/functions/006E41D0/decomp.c"

/* Recovered from embedded debug metadata:
   E:\Ourlib\Sapp.cpp
   AppClassTy::AddDecodeMessage

   Statically linked library function [OURLIB_SAPP].
   Evidence: E:\Ourlib\Sapp.cpp
   Implementation is intentionally excluded from the LLM decompilation corpus. */

int __thiscall st::fn_006E41D0(AppClassTy *this,undefined4 *param_1)

{
  AppClassTy *pAVar1;
  int errorCode;
  DArrayTy *pDVar2;
  int iVar3;
  InternalExceptionFrame local_50;
  int local_c;
  AppClassTy *local_8;

  local_c = 0;
  local_50.previous = g_currentExceptionFrame;
  g_currentExceptionFrame = &local_50;
  local_8 = this;
  errorCode = st::fn_0072D7F0(local_50.jumpBuffer,0);
  pAVar1 = local_8;
  if (errorCode == 0) {
    if (local_8->field_0014 == 0) {
      pDVar2 = st::fn_006AE290((DArrayTy *)0x0,10,0x10,10);
      STLibraryStoreWord<0x14>(*pAVar1,pDVar2);
    }
    st::fn_006AE1C0((DArrayTy *)pAVar1->field_0014,param_1);
    g_currentExceptionFrame = local_50.previous;
    return local_c;
  }
  g_currentExceptionFrame = local_50.previous;
  iVar3 = st::fn_006AD4D0("E:\\Ourlib\\Sapp.cpp",0x142,0,errorCode,DAT_007a4ccc,
                             "AppClassTy::AddDecodeMessage Error !");
  if (iVar3 != 0) {
    STLibraryBreakpoint();
  }
  st::fn_006A5E40(errorCode,0,"E:\\Ourlib\\Sapp.cpp",0x143);
  return errorCode;
}
