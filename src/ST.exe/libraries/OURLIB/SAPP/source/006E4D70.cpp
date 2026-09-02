#include "st/generated.hpp"
// LIBRARY_OURLIB_SAPP; reference only
#line 1 "decomp/ST.exe/libraries/OURLIB/SAPP/functions/006E4D70/decomp.c"

/* Recovered from embedded debug metadata:
   E:\Ourlib\Sapp.cpp
   AppClassTy::LifeToAllSystem

   Statically linked library function [OURLIB_SAPP].
   Evidence: E:\Ourlib\Sapp.cpp
   Implementation is intentionally excluded from the LLM decompilation corpus. */

int __thiscall st::fn_006E4D70(AppClassTy *this,int param_1)

{
  uint uVar1;
  code *pcVar2;
  int iVar3;
  int *piVar4;
  int iVar5;
  uint uVar6;
  uint uVar7;
  InternalExceptionFrame local_4c;
  AppClassTy *local_8;

  local_4c.previous = g_currentExceptionFrame;
  g_currentExceptionFrame = &local_4c;
  local_8 = this;
  iVar3 = st::fn_0072D7F0(local_4c.jumpBuffer,0);
  if (iVar3 != 0) {
    g_currentExceptionFrame = local_4c.previous;
    iVar5 = st::fn_006AD4D0("E:\\Ourlib\\Sapp.cpp",0x297,0,iVar3,&DAT_007a4ccc,
                               "AppClassTy::LifeToAllSystem Error !");
    if (iVar5 == 0) {
      st::fn_006A5E40(iVar3,0,"E:\\Ourlib\\Sapp.cpp",0x298);
      return iVar3;
    }
    pcVar2 = (code *)swi(3);
    iVar3 = (*pcVar2)();
    return iVar3;
  }
  uVar6 = *(uint *)(param_1 + 0xc);
  uVar7 = 0;
  if (0 < (int)uVar6) {
    do {
      if (uVar7 < uVar6) {
        piVar4 = (int *)(*(int *)(param_1 + 8) * uVar7 + *(int *)(param_1 + 0x1c));
      }
      else {
        piVar4 = (int *)0x0;
      }
      if (*piVar4 == 1) {
        if (uVar7 < uVar6) {
          iVar3 = *(int *)(param_1 + 8) * uVar7 + *(int *)(param_1 + 0x1c);
        }
        else {
          iVar3 = 0;
        }
        iVar3 = (**(code **)(**(int **)(iVar3 + 4) + 0x1c))();
        if (iVar3 != 0) {
          st::fn_006A5E40
                    (iVar3,g_overwriteContext_007ED77C,"E:\\Ourlib\\Sapp.cpp",0x28d);
        }
        uVar1 = *(uint *)(param_1 + 0xc);
        if (((int)uVar1 < (int)uVar6) && (uVar7 = uVar7 + (uVar1 - uVar6), (int)uVar7 < 0)) {
          g_currentExceptionFrame = local_4c.previous;
          return 0;
        }
        if (uVar7 < uVar1) {
          iVar3 = *(int *)(param_1 + 8) * uVar7 + *(int *)(param_1 + 0x1c);
        }
        else {
          iVar3 = 0;
        }
        if (*(int *)(iVar3 + 8) != 0) {
          if (uVar7 < uVar1) {
            iVar3 = *(int *)(param_1 + 8) * uVar7 + *(int *)(param_1 + 0x1c);
          }
          else {
            iVar3 = 0;
          }
          iVar3 = st::fn_006E4D70(local_8,*(int *)(iVar3 + 8));
          if (iVar3 != 0) {
            st::fn_006A5E40
                      (iVar3,g_overwriteContext_007ED77C,"E:\\Ourlib\\Sapp.cpp",0x293);
          }
        }
      }
      uVar6 = *(uint *)(param_1 + 0xc);
      uVar7 = uVar7 + 1;
    } while ((int)uVar7 < (int)uVar6);
  }
  g_currentExceptionFrame = local_4c.previous;
  return 0;
}
