
/* Recovered from embedded debug metadata:
   E:\Ourlib\Sapp.cpp
   AppClassTy::PostNextMessage

   Statically linked library function [OURLIB_SAPP].
   Evidence: E:\Ourlib\Sapp.cpp
   Implementation is intentionally excluded from the LLM decompilation corpus. */

int __thiscall AppClassTy::PostNextMessage(AppClassTy *this,undefined4 *param_1)

{
  int errorCode;
  int iVar1;
  InternalExceptionFrame local_4c;
  AppClassTy *local_8;

  local_4c.previous = g_currentExceptionFrame;
  g_currentExceptionFrame = &local_4c;
  local_8 = this;
  errorCode = Library::MSVCRT::__setjmp3(local_4c.jumpBuffer,0);
  if (errorCode == 0) {
    if ((DArrayTy *)local_8->field_002C != (DArrayTy *)0x0) {
      Library::DKW::TBL::DArrayAppend((DArrayTy *)local_8->field_002C,param_1);
    }
    g_currentExceptionFrame = local_4c.previous;
    return 0;
  }
  g_currentExceptionFrame = local_4c.previous;
  iVar1 = ReportDebugMessage(s_E__Ourlib_Sapp_cpp_007ee78c,0xba,0,errorCode,&DAT_007a4ccc,
                             s_AppClassTy__PostNextMessage_Erro_007ee880);
  if (iVar1 != 0) {
    STLibraryBreakpoint();
  }
  RaiseInternalException(errorCode,0,s_E__Ourlib_Sapp_cpp_007ee78c,0xbb);
  return errorCode;
}
