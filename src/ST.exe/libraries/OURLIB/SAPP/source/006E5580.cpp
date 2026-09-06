#include "st/generated.hpp"
// LIBRARY_OURLIB_SAPP; reference only
#line 1 "decomp/ST.exe/libraries/OURLIB/SAPP/functions/006E5580/decomp.c"

/* Recovered from embedded debug metadata:
   E:\Ourlib\Sapp.cpp
   SystemClassTy::CreateObject

   Statically linked library function [OURLIB_SAPP].
   Evidence: E:\Ourlib\Sapp.cpp
   Implementation is intentionally excluded from the LLM decompilation corpus. */

int __thiscall
st::fn_006E5580
          (SystemClassTy *this,STObjectTypeId param_1,undefined4 *param_2,int *param_3,
          undefined4 param_4,undefined4 param_5)

{
  code *pcVar1;
  int iVar2;
  undefined4 *puVar3;
  int iVar4;
  undefined4 *puVar5;
  InternalExceptionFrame local_6c;
  undefined4 local_28 [8];


  SystemClassTy *local_8;

  local_6c.previous = g_currentExceptionFrame;
  g_currentExceptionFrame = &local_6c;
  local_8 = this;
  iVar2 = st::fn_0072D7F0(local_6c.jumpBuffer,0);
  if (iVar2 == 0) {
    puVar3 = (undefined4 *)st::fn_006E54B0(local_8,param_1,param_2,param_3,param_5);
    puVar5 = local_28;
    for (iVar2 = 8; iVar2 != 0; iVar2 = iVar2 + -1) {
      *puVar5 = 0;
      puVar5 = puVar5 + 1;
    }
    STLibraryView<undefined4, 0x10>(local_28) = 2;
    STLibraryView<undefined4, 0x14>(local_28) = param_4;
    iVar2 = (**(code **)*puVar3)(local_28);
    if (iVar2 == 0xffff) {
      st::fn_006A5E40(0xffff,g_overwriteContext_007ED77C,"E:\\Ourlib\\Sapp.cpp",0x3c1)
      ;
    }
    g_currentExceptionFrame = local_6c.previous;
    return 0;
  }
  g_currentExceptionFrame = local_6c.previous;
  iVar4 = st::fn_006AD4D0("E:\\Ourlib\\Sapp.cpp",0x3c3,0,iVar2,DAT_007a4ccc,
                             "SystemClassTy::CreateObject");
  if (iVar4 != 0) {
    pcVar1 = (code *)swi(3);
    iVar2 = (*pcVar1)();
    return iVar2;
  }
  st::fn_006A5E40(iVar2,0,"E:\\Ourlib\\Sapp.cpp",0x3c4);
  return iVar2;
}
