#include "st/generated.hpp"
// LIBRARY_OURLIB_SAPP; reference only
#line 1 "decomp/ST.exe/libraries/OURLIB/SAPP/functions/006E4370/decomp.c"

/* Recovered from embedded debug metadata:
   E:\Ourlib\Sapp.cpp
   AppClassTy::DecodeMessage

   Statically linked library function [OURLIB_SAPP].
   Evidence: E:\Ourlib\Sapp.cpp
   Implementation is intentionally excluded from the LLM decompilation corpus.

   [STPrototypeApplier] Propagated parameter 1.
   Evidence: 0056CBD0 -> 006E4370 @ 0056CC1C

   [STPrototypeApplier] Propagated parameter 2.
   Evidence: 0056CBD0 -> 006E4370 @ 0056CC1C

   [STPrototypeApplier] Propagated parameter 3.
   Evidence: 0056CBD0 -> 006E4370 @ 0056CC1C */

int __thiscall
st::fn_006E4370
          (AppClassTy *this,STAppC_MainWindowProc_param_2Enum param_1,uint param_2,uint param_3)

{
  uint uVar1;
  code *pcVar2;
  AppClassTy *this_00;
  int iVar3;
  STAppC_MainWindowProc_param_2Enum *pSVar4;
  int iVar5;
  InternalExceptionFrame local_6c;
  RecoveredRecord_006E3DB0_0F66DDCF local_28;
  STAppC_MainWindowProc_param_2Enum local_18;
  uint local_14;
  uint local_10;
  AppClassTy *local_8;

  local_6c.previous = g_currentExceptionFrame;
  g_currentExceptionFrame = &local_6c;
  local_8 = this;
  iVar3 = st::fn_0072D7F0(local_6c.jumpBuffer,0);
  this_00 = local_8;
  if (iVar3 == 0) {
    if (local_8->field_0014 != 0) {
      *(undefined4 *)(local_8->field_0014 + 4) = 0;
      while( true ) {
        iVar3 = this_00->field_0014;
        uVar1 = *(uint *)(iVar3 + 4);
        if (uVar1 < *(uint *)(iVar3 + 0xc)) {
          pSVar4 = (STAppC_MainWindowProc_param_2Enum *)
                   (*(int *)(iVar3 + 8) * uVar1 + *(int *)(iVar3 + 0x1c));
          *(uint *)(iVar3 + 4) = uVar1 + 1;
        }
        else {
          pSVar4 = (STAppC_MainWindowProc_param_2Enum *)0x0;
        }
        if (pSVar4 == (STAppC_MainWindowProc_param_2Enum *)0x0) break;
        if (*pSVar4 == param_1) {
          STLibraryView<uint, 0x4>(local_28) = 1;
          STLibraryView<uint, 0x0>(local_28) = DAT_00856d6c;
          local_18 = pSVar4[1];
          local_14 = param_2;
          local_10 = param_3;
          st::fn_006E3DD0(this_00,pSVar4[2],pSVar4[3],&local_28);
        }
      }
    }
    g_currentExceptionFrame = local_6c.previous;
    return 0;
  }
  g_currentExceptionFrame = local_6c.previous;
  iVar5 = st::fn_006AD4D0("E:\\Ourlib\\Sapp.cpp",0x178,0,iVar3,DAT_007a4ccc,
                             "AppClassTy::DecodeMessage Error !");
  if (iVar5 != 0) {
    pcVar2 = (code *)swi(3);
    iVar3 = (*pcVar2)();
    return iVar3;
  }
  st::fn_006A5E40(iVar3,0,"E:\\Ourlib\\Sapp.cpp",0x179);
  return iVar3;
}
