#include "st/generated.hpp"
// LIBRARY_OURLIB_SAPP; reference only
#line 1 "decomp/ST.exe/libraries/OURLIB/SAPP/functions/006E54B0/decomp.c"

/* Recovered from embedded debug metadata:
   E:\Ourlib\Sapp.cpp
   SystemClassTy::_CreateObject

   Statically linked library function [OURLIB_SAPP].
   Evidence: E:\Ourlib\Sapp.cpp
   Implementation is intentionally excluded from the LLM decompilation corpus. */

int __thiscall
st::fn_006E54B0
          (SystemClassTy *this,int param_1,undefined4 *param_2,int *param_3,undefined4 param_4)

{
  code *pcVar1;
  SystemClassTy *pSVar2;
  int iVar3;
  int iVar4;
  InternalExceptionFrame local_54;
  undefined4 local_10;
  int local_c;
  SystemClassTy *local_8;

  local_54.previous = g_currentExceptionFrame;
  g_currentExceptionFrame = &local_54;
  local_8 = this;
  iVar3 = st::fn_0072D7F0(local_54.jumpBuffer,0);
  pSVar2 = local_8;
  if (iVar3 == 0) {
    local_10 = param_4;
    local_c = st::fn_006E3810(local_8->app,param_1,param_4);
    if (param_2 != (undefined4 *)0x0) {
      *param_2 = *(undefined4 *)(local_c + 8);
    }
    if (param_3 != (int *)0x0) {
      *param_3 = local_c;
    }
    *(SystemClassTy **)(local_c + 0xc) = pSVar2;
    st::fn_006AE1C0(pSVar2->objects,&local_10);
    g_currentExceptionFrame = local_54.previous;
    return local_c;
  }
  g_currentExceptionFrame = local_54.previous;
  iVar4 = st::fn_006AD4D0("E:\\Ourlib\\Sapp.cpp",0x3b3,0,iVar3,
                             "SystemClassTy::_CreateObject error , type == %ld, 0x%08lX",param_1,param_1);
  if (iVar4 != 0) {
    pcVar1 = (code *)swi(3);
    iVar3 = (*pcVar1)();
    return iVar3;
  }
  st::fn_006A5E40(iVar3,0,"E:\\Ourlib\\Sapp.cpp",0x3b4);
  return 0;
}
