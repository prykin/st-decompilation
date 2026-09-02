#include "st/generated.hpp"
// LIBRARY_OURLIB_SAPP; reference only
#line 1 "recovery/ST.exe/libraries/OURLIB/SAPP/breakpoint_view/machine/functions/006E40E0/decomp.c"

/* Recovered from embedded debug metadata:
   E:\Ourlib\Sapp.cpp
   AppClassTy::SendMessageToAllChild

   Statically linked library function [OURLIB_SAPP].
   Evidence: E:\Ourlib\Sapp.cpp
   Implementation is intentionally excluded from the LLM decompilation corpus. */

int __thiscall st::fn_006E40E0(AppClassTy *this,int param_1,int param_2)

{
  AppClassTy *this_00;
  int iVar1;
  int iVar2;
  InternalExceptionFrame local_50;
  AppClassTy *local_c;
  int local_8;

  local_8 = 0;
  local_50.previous = g_currentExceptionFrame;
  g_currentExceptionFrame = &local_50;
  local_c = this;
  iVar1 = st::fn_0072D7F0(local_50.jumpBuffer,0);
  this_00 = local_c;
  if (iVar1 != 0) {
    g_currentExceptionFrame = local_50.previous;
    iVar2 = st::fn_006AD4D0("E:\\Ourlib\\Sapp.cpp",0x135,0,iVar1,DAT_007a4ccc,
                               "AppClassTy::SendMessageToAllChild Error !");
    if (iVar2 != 0) {
      STLibraryBreakpoint();
    }
    st::fn_006A5E40(iVar1,0,"E:\\Ourlib\\Sapp.cpp",0x136);
    return 0xffff;
  }
  iVar1 = st::fn_006E45A0(local_c,param_1);
  if ((iVar1 != 0) && (*(int *)(iVar1 + 8) != 0)) {
    iVar1 = st::fn_006E3BF0(this_00,*(int *)(iVar1 + 8),param_2);
    local_8 = 0;
    if (iVar1 != 0) {
      local_8 = iVar1;
      st::fn_006A5E40(iVar1,g_overwriteContext_007ED77C,"E:\\Ourlib\\Sapp.cpp",0x132);
      g_currentExceptionFrame = local_50.previous;
      return iVar1;
    }
  }
  g_currentExceptionFrame = local_50.previous;
  return local_8;
}
