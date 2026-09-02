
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
AppClassTy::DecodeMessage
          (AppClassTy *this,STAppC_MainWindowProc_param_2Enum param_1,uint param_2,uint param_3)

{
  uint uVar1;
  AppClassTy *this_00;
  int iVar2;
  STAppC_MainWindowProc_param_2Enum *pSVar3;
  int iVar4;
  InternalExceptionFrame local_6c;
  RecoveredRecord_006E3DB0_0F66DDCF local_28;
  STAppC_MainWindowProc_param_2Enum local_18;
  uint local_14;
  uint local_10;
  AppClassTy *local_8;

  local_6c.previous = g_currentExceptionFrame;
  g_currentExceptionFrame = &local_6c;
  local_8 = this;
  iVar2 = Library::MSVCRT::__setjmp3(local_6c.jumpBuffer,0);
  this_00 = local_8;
  if (iVar2 == 0) {
    if (local_8->field_0014 != 0) {
      *(undefined4 *)(local_8->field_0014 + 4) = 0;
      while( true ) {
        iVar2 = this_00->field_0014;
        uVar1 = *(uint *)(iVar2 + 4);
        if (uVar1 < *(uint *)(iVar2 + 0xc)) {
          pSVar3 = (STAppC_MainWindowProc_param_2Enum *)
                   (*(int *)(iVar2 + 8) * uVar1 + *(int *)(iVar2 + 0x1c));
          *(uint *)(iVar2 + 4) = uVar1 + 1;
        }
        else {
          pSVar3 = (STAppC_MainWindowProc_param_2Enum *)0x0;
        }
        if (pSVar3 == (STAppC_MainWindowProc_param_2Enum *)0x0) break;
        if (*pSVar3 == param_1) {
          local_28._4_4_ = 1;
          local_28._0_4_ = DAT_00856d6c;
          local_18 = pSVar3[1];
          local_14 = param_2;
          local_10 = param_3;
          SendMessage(this_00,pSVar3[2],pSVar3[3],&local_28);
        }
      }
    }
    g_currentExceptionFrame = local_6c.previous;
    return 0;
  }
  g_currentExceptionFrame = local_6c.previous;
  iVar4 = ReportDebugMessage(s_E__Ourlib_Sapp_cpp_007ee78c,0x178,0,iVar2,&DAT_007a4ccc,
                             s_AppClassTy__DecodeMessage_Error___007ee94c);
  if (iVar4 != 0) {
    STLibraryBreakpoint();
  }
  RaiseInternalException(iVar2,0,s_E__Ourlib_Sapp_cpp_007ee78c,0x179);
  return iVar2;
}
