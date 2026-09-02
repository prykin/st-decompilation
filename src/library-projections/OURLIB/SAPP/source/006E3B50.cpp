#include "st/generated.hpp"
// LIBRARY_OURLIB_SAPP; reference only
#line 1 "recovery/ST.exe/libraries/OURLIB/SAPP/breakpoint_view/machine/functions/006E3B50/decomp.c"

/* Recovered from embedded debug metadata:
   E:\Ourlib\Sapp.cpp
   AppClassTy::PostNextMessage

   Statically linked library function [OURLIB_SAPP].
   Evidence: E:\Ourlib\Sapp.cpp
   Implementation is intentionally excluded from the LLM decompilation corpus. */

int __thiscall st::fn_006E3B50(AppClassTy *this,undefined4 *param_1)

{
  int errorCode;
  int iVar1;
  InternalExceptionFrame local_4c;
  AppClassTy *local_8;

  local_4c.previous = g_currentExceptionFrame;
  g_currentExceptionFrame = &local_4c;
  local_8 = this;
  errorCode = st::fn_0072D7F0(local_4c.jumpBuffer,0);
  if (errorCode == 0) {
    if ((DArrayTy *)local_8->field_002C != (DArrayTy *)0x0) {
      st::fn_006AE1C0((DArrayTy *)local_8->field_002C,param_1);
    }
    g_currentExceptionFrame = local_4c.previous;
    return 0;
  }
  g_currentExceptionFrame = local_4c.previous;
  iVar1 = st::fn_006AD4D0("E:\\Ourlib\\Sapp.cpp",0xba,0,errorCode,DAT_007a4ccc,
                             "AppClassTy::PostNextMessage Error !");
  if (iVar1 != 0) {
    STLibraryBreakpoint();
  }
  st::fn_006A5E40(errorCode,0,"E:\\Ourlib\\Sapp.cpp",0xbb);
  return errorCode;
}
