#include "st/generated.hpp"
// LIBRARY_OURLIB_SAPP; reference only
#line 1 "recovery/ST.exe/libraries/OURLIB/SAPP/breakpoint_view/machine/functions/006E3810/decomp.c"

/* Recovered from embedded debug metadata:
   E:\Ourlib\Sapp.cpp
   AppClassTy::CreateObject

   Statically linked library function [OURLIB_SAPP].
   Evidence: E:\Ourlib\Sapp.cpp
   Implementation is intentionally excluded from the LLM decompilation corpus. */

int __thiscall st::fn_006E3810(AppClassTy *this,STObjectTypeId param_1,undefined4 param_2)

{
  STObjectTypeId *pSVar1;
  STObjectTypeId *pSVar2;
  STObjectTypeId SVar3;
  AppClassTy *pAVar4;
  STObjectTypeId *pSVar5;
  int iVar6;
  InternalExceptionFrame local_54;
  undefined4 local_10;
  int local_c;
  AppClassTy *local_8;

  local_54.previous = g_currentExceptionFrame;
  g_currentExceptionFrame = &local_54;
  local_8 = this;
  local_c = st::fn_0072D7F0(local_54.jumpBuffer,0);
  pAVar4 = local_8;
  if (local_c != 0) {
    g_currentExceptionFrame = local_54.previous;
    iVar6 = st::fn_006AD4D0("E:\\Ourlib\\Sapp.cpp",0x8c,0,local_c,DAT_007a4ccc,
                               "AppClassTy::CreateObject Error !");
    if (iVar6 != 0) {
      STLibraryBreakpoint();
    }
    st::fn_006A5E40(-2,0,"E:\\Ourlib\\Sapp.cpp",0x8d);
    return 0;
  }
  pSVar2 = (STObjectTypeId *)local_8->field_0008;
  if (pSVar2 == (STObjectTypeId *)0x0) {
    st::fn_006A5E40(-4,g_overwriteContext_007ED77C,"E:\\Ourlib\\Sapp.cpp",0x7e);
  }
  else {
    iVar6 = 0;
    SVar3 = *pSVar2;
    pSVar5 = pSVar2;
    while (SVar3 != ST_OBJECT_TYPE_END) {
      if (SVar3 == param_1) {
        local_c = (*(code *)pSVar2[iVar6 * 2 + 1])();
        break;
      }
      pSVar1 = pSVar5 + 2;
      pSVar5 = pSVar5 + 2;
      iVar6 = iVar6 + 1;
      SVar3 = *pSVar1;
    }
  }
  if (local_c == 0) {
    iVar6 = st::fn_006AD4D0("E:\\Ourlib\\Sapp.cpp",0x80,0,0,
                               "Not found function for creating object with type %ld, 0x%08lX",param_1,param_1);
    if (iVar6 != 0) {
      STLibraryBreakpoint();
    }
    st::fn_006A5E40(-0x34,g_overwriteContext_007ED77C,"E:\\Ourlib\\Sapp.cpp",0x81);
  }
  if (*(int *)(local_c + 8) == 0) {
    local_10 = param_2;
    *(STObjectTypeId *)(local_c + 4) = param_1;
    *(undefined4 *)(local_c + 8) = pAVar4->field_0004;
    pAVar4->field_0004 = pAVar4->field_0004 + 1;
    *(AppClassTy **)(local_c + 0x10) = pAVar4;
  }
  st::fn_006AE1C0((DArrayTy *)pAVar4->field_000C,&local_10);
  g_currentExceptionFrame = local_54.previous;
  return local_c;
}
