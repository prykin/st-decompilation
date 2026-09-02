#include "st/generated.hpp"
// LIBRARY_OURLIB_SAPP; reference only
#line 1 "decomp/ST.exe/libraries/OURLIB/SAPP/functions/006E51F0/decomp.c"

/* Recovered from embedded debug metadata:
   E:\Ourlib\Sapp.cpp
   SystemClassTy::InitSystem

   Statically linked library function [OURLIB_SAPP].
   Evidence: E:\Ourlib\Sapp.cpp
   Implementation is intentionally excluded from the LLM decompilation corpus. */

int __thiscall st::fn_006E51F0(SystemClassTy *this)

{
  code *pcVar1;
  SystemClassTy *this_00;
  int iVar2;
  DArrayTy *pDVar3;
  int iVar4;
  InternalExceptionFrame local_4c;
  SystemClassTy *local_8;

  local_4c.previous = g_currentExceptionFrame;
  g_currentExceptionFrame = &local_4c;
  local_8 = this;
  iVar2 = st::fn_0072D7F0(local_4c.jumpBuffer,0);
  if (iVar2 == 0) {
    pDVar3 = st::fn_006AE290((DArrayTy *)0x0,0x14,8,0x14);
    this_00 = local_8;
    local_8->objects = pDVar3;
    pDVar3 = st::fn_006AE290((DArrayTy *)0x0,0x14,0x20,10);
    this_00->messages = pDVar3;
    pDVar3 = st::fn_006AE290((DArrayTy *)0x0,0x14,0x20,10);
    this_00->nextMessages = pDVar3;
    iVar2 = (*this_00->vtable->CreateSystemObjects)(this_00);
    if (iVar2 != 0) {
      st::fn_006A5E40(iVar2,g_overwriteContext_007ED77C,"E:\\Ourlib\\Sapp.cpp",0x364);
    }
    g_currentExceptionFrame = local_4c.previous;
    return 0;
  }
  g_currentExceptionFrame = local_4c.previous;
  iVar4 = st::fn_006AD4D0("E:\\Ourlib\\Sapp.cpp",0x366,0,iVar2,&DAT_007a4ccc,
                             "SystemClassTy::InitSystem Error !");
  if (iVar4 != 0) {
    pcVar1 = (code *)swi(3);
    iVar2 = (*pcVar1)();
    return iVar2;
  }
  st::fn_006A5E40(iVar2,0,"E:\\Ourlib\\Sapp.cpp",0x367);
  return iVar2;
}
