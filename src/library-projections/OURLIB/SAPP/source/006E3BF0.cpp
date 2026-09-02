#include "st/generated.hpp"
// LIBRARY_OURLIB_SAPP; reference only
#line 1 "recovery/ST.exe/libraries/OURLIB/SAPP/breakpoint_view/machine/functions/006E3BF0/decomp.c"

/* Recovered from embedded debug metadata:
   E:\Ourlib\Sapp.cpp
   AppClassTy::SendMessageToAllSystemsInArr

   Statically linked library function [OURLIB_SAPP].
   Evidence: E:\Ourlib\Sapp.cpp
   Implementation is intentionally excluded from the LLM decompilation corpus. */

int __thiscall st::fn_006E3BF0(AppClassTy *this,int param_1,int param_2)

{
  uint uVar1;
  uint uVar2;
  int iVar3;
  int *piVar4;
  int iVar5;
  uint uVar6;
  InternalExceptionFrame local_54;
  AppClassTy *local_10;
  uint local_c;
  int local_8;

  local_8 = 0;
  local_54.previous = g_currentExceptionFrame;
  g_currentExceptionFrame = &local_54;
  local_10 = this;
  iVar3 = st::fn_0072D7F0(local_54.jumpBuffer,0);
  if (iVar3 != 0) {
    g_currentExceptionFrame = local_54.previous;
    iVar5 = st::fn_006AD4D0("E:\\Ourlib\\Sapp.cpp",0xdf,0,iVar3,DAT_007a4ccc,
                               "AppClassTy::SendMessageToAllSystemsInArr Error !");
    if (iVar5 != 0) {
      STLibraryBreakpoint();
    }
    st::fn_006A5E40(iVar3,0,"E:\\Ourlib\\Sapp.cpp",0xe0);
    return iVar3;
  }
  local_c = *(uint *)(param_1 + 0xc);
  uVar6 = 0;
  if (0 < (int)local_c) {
    do {
      if ((*(uint *)(param_2 + 0xc) & 0x80000000) == 0) {
        if (uVar6 < local_c) {
          piVar4 = (int *)(*(int *)(param_1 + 8) * uVar6 + *(int *)(param_1 + 0x1c));
        }
        else {
          piVar4 = (int *)0x0;
        }
        if (*piVar4 == 1) goto LAB_006e3c65;
      }
      else {
LAB_006e3c65:
        if (uVar6 < local_c) {
          iVar3 = *(int *)(param_1 + 8) * uVar6 + *(int *)(param_1 + 0x1c);
        }
        else {
          iVar3 = 0;
        }
        iVar3 = (**(code **)(**(int **)(iVar3 + 4) + 0x20))(param_2);
        local_8 = iVar3;
        if (iVar3 != 0) {
          st::fn_006A5E40
                    (iVar3,g_overwriteContext_007ED77C,"E:\\Ourlib\\Sapp.cpp",0xca);
        }
        uVar1 = *(uint *)(param_1 + 0xc);
        if ((uVar1 < local_c) && (uVar6 = uVar6 + (uVar1 - local_c), (int)uVar6 < 0)) {
          g_currentExceptionFrame = local_54.previous;
          return iVar3;
        }
        if (uVar6 < uVar1) {
          iVar3 = *(int *)(param_1 + 8) * uVar6 + *(int *)(param_1 + 0x1c);
        }
        else {
          iVar3 = 0;
        }
        st::fn_006E5C70(*(SystemClassTy **)(iVar3 + 4),param_2);
        uVar2 = *(uint *)(param_1 + 0xc);
        if ((uVar2 < uVar1) && (uVar6 = uVar6 + (uVar2 - uVar1), (int)uVar6 < 0)) {
          g_currentExceptionFrame = local_54.previous;
          return local_8;
        }
        if (uVar6 < uVar2) {
          iVar3 = *(int *)(param_1 + 8) * uVar6 + *(int *)(param_1 + 0x1c);
        }
        else {
          iVar3 = 0;
        }
        if (*(int *)(iVar3 + 8) != 0) {
          if (uVar6 < uVar2) {
            iVar3 = *(int *)(param_1 + 8) * uVar6 + *(int *)(param_1 + 0x1c);
          }
          else {
            iVar3 = 0;
          }
          local_8 = st::fn_006E3BF0(local_10,*(int *)(iVar3 + 8),param_2);
          if (local_8 != 0) {
            st::fn_006A5E40
                      (local_8,g_overwriteContext_007ED77C,"E:\\Ourlib\\Sapp.cpp",0xd9);
          }
        }
      }
      local_c = *(uint *)(param_1 + 0xc);
      uVar6 = uVar6 + 1;
    } while ((int)uVar6 < (int)local_c);
  }
  g_currentExceptionFrame = local_54.previous;
  return local_8;
}
