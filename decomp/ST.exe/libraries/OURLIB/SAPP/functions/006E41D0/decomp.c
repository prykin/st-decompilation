
/* Recovered from embedded debug metadata:
   E:\Ourlib\Sapp.cpp
   AppClassTy::AddDecodeMessage

   Statically linked library function [OURLIB_SAPP].
   Evidence: E:\Ourlib\Sapp.cpp
   Implementation is intentionally excluded from the LLM decompilation corpus. */

int __thiscall AppClassTy::AddDecodeMessage(AppClassTy *this,undefined4 *param_1)

{
  code *pcVar1;
  AppClassTy *pAVar2;
  int iVar3;
  DArrayTy *pDVar4;
  int iVar5;
  InternalExceptionFrame local_50;
  int local_c;
  AppClassTy *local_8;

  local_c = 0;
  local_50.previous = g_currentExceptionFrame;
  g_currentExceptionFrame = &local_50;
  local_8 = this;
  iVar3 = Library::MSVCRT::__setjmp3(local_50.jumpBuffer,0);
  pAVar2 = local_8;
  if (iVar3 == 0) {
    if (local_8->field_0014 == 0) {
      pDVar4 = Library::DKW::TBL::DArrayCreate((DArrayTy *)0x0,10,0x10,10);
      pAVar2->field_0014 = pDVar4;
    }
    Library::DKW::TBL::DArrayAppend((DArrayTy *)pAVar2->field_0014,param_1);
    g_currentExceptionFrame = local_50.previous;
    return local_c;
  }
  g_currentExceptionFrame = local_50.previous;
  iVar5 = ReportDebugMessage(s_E__Ourlib_Sapp_cpp_007ee78c,0x142,0,iVar3,&DAT_007a4ccc,
                             s_AppClassTy__AddDecodeMessage_Err_007ee924);
  if (iVar5 != 0) {
    pcVar1 = (code *)swi(3);
    iVar3 = (*pcVar1)();
    return iVar3;
  }
  RaiseInternalException(iVar3,0,s_E__Ourlib_Sapp_cpp_007ee78c,0x143);
  return iVar3;
}
