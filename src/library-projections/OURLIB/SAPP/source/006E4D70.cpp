#include "st/generated.hpp"
// LIBRARY_OURLIB_SAPP; reference only
#line 1 "recovery/ST.exe/libraries/OURLIB/SAPP/breakpoint_view/machine/functions/006E4D70/decomp.c"

/* Recovered from embedded debug metadata:
   E:\Ourlib\Sapp.cpp
   AppClassTy::LifeToAllSystem

   Statically linked library function [OURLIB_SAPP].
   Evidence: E:\Ourlib\Sapp.cpp
   Implementation is intentionally excluded from the LLM decompilation corpus. */

int __thiscall st::fn_006E4D70(AppClassTy *this,int param_1)

{
  uint uVar1;
  int iVar2;
  int *piVar3;
  int iVar4;
  uint uVar5;
  uint uVar6;
  InternalExceptionFrame local_4c;
  AppClassTy *local_8;

  local_4c.previous = g_currentExceptionFrame;
  g_currentExceptionFrame = &local_4c;
  local_8 = this;
  iVar2 = st::fn_0072D7F0(local_4c.jumpBuffer,0);
  if (iVar2 != 0) {
    g_currentExceptionFrame = local_4c.previous;
    iVar4 = st::fn_006AD4D0("E:\\Ourlib\\Sapp.cpp",0x297,0,iVar2,DAT_007a4ccc,
                               "AppClassTy::LifeToAllSystem Error !");
    if (iVar4 != 0) {
      STLibraryBreakpoint();
    }
    st::fn_006A5E40(iVar2,0,"E:\\Ourlib\\Sapp.cpp",0x298);
    return iVar2;
  }
  uVar5 = *(uint *)(param_1 + 0xc);
  uVar6 = 0;
  if (0 < (int)uVar5) {
    do {
      if (uVar6 < uVar5) {
        piVar3 = (int *)(*(int *)(param_1 + 8) * uVar6 + *(int *)(param_1 + 0x1c));
      }
      else {
        piVar3 = (int *)0x0;
      }
      if (*piVar3 == 1) {
        if (uVar6 < uVar5) {
          iVar2 = *(int *)(param_1 + 8) * uVar6 + *(int *)(param_1 + 0x1c);
        }
        else {
          iVar2 = 0;
        }
        iVar2 = (**(code **)(**(int **)(iVar2 + 4) + 0x1c))();
        if (iVar2 != 0) {
          st::fn_006A5E40
                    (iVar2,g_overwriteContext_007ED77C,"E:\\Ourlib\\Sapp.cpp",0x28d);
        }
        uVar1 = *(uint *)(param_1 + 0xc);
        if (((int)uVar1 < (int)uVar5) && (uVar6 = uVar6 + (uVar1 - uVar5), (int)uVar6 < 0)) {
          g_currentExceptionFrame = local_4c.previous;
          return 0;
        }
        if (uVar6 < uVar1) {
          iVar2 = *(int *)(param_1 + 8) * uVar6 + *(int *)(param_1 + 0x1c);
        }
        else {
          iVar2 = 0;
        }
        if (*(int *)(iVar2 + 8) != 0) {
          if (uVar6 < uVar1) {
            iVar2 = *(int *)(param_1 + 8) * uVar6 + *(int *)(param_1 + 0x1c);
          }
          else {
            iVar2 = 0;
          }
          iVar2 = st::fn_006E4D70(local_8,*(int *)(iVar2 + 8));
          if (iVar2 != 0) {
            st::fn_006A5E40
                      (iVar2,g_overwriteContext_007ED77C,"E:\\Ourlib\\Sapp.cpp",0x293);
          }
        }
      }
      uVar5 = *(uint *)(param_1 + 0xc);
      uVar6 = uVar6 + 1;
    } while ((int)uVar6 < (int)uVar5);
  }
  g_currentExceptionFrame = local_4c.previous;
  return 0;
}
