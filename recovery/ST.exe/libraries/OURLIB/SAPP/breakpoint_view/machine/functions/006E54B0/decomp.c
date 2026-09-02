
/* Recovered from embedded debug metadata:
   E:\Ourlib\Sapp.cpp
   SystemClassTy::_CreateObject

   Statically linked library function [OURLIB_SAPP].
   Evidence: E:\Ourlib\Sapp.cpp
   Implementation is intentionally excluded from the LLM decompilation corpus. */

int __thiscall
SystemClassTy::_CreateObject
          (SystemClassTy *this,int param_1,undefined4 *param_2,int *param_3,undefined4 param_4)

{
  SystemClassTy *pSVar1;
  int errorCode;
  int iVar2;
  InternalExceptionFrame local_54;
  undefined4 local_10;
  int local_c;
  SystemClassTy *local_8;

  local_54.previous = g_currentExceptionFrame;
  g_currentExceptionFrame = &local_54;
  local_8 = this;
  errorCode = Library::MSVCRT::__setjmp3(local_54.jumpBuffer,0);
  pSVar1 = local_8;
  if (errorCode == 0) {
    local_10 = param_4;
    local_c = AppClassTy::CreateObject(local_8->app,param_1,param_4);
    if (param_2 != (undefined4 *)0x0) {
      *param_2 = *(undefined4 *)(local_c + 8);
    }
    if (param_3 != (int *)0x0) {
      *param_3 = local_c;
    }
    *(SystemClassTy **)(local_c + 0xc) = pSVar1;
    Library::DKW::TBL::DArrayAppend(pSVar1->objects,&local_10);
    g_currentExceptionFrame = local_54.previous;
    return local_c;
  }
  g_currentExceptionFrame = local_54.previous;
  iVar2 = ReportDebugMessage(s_E__Ourlib_Sapp_cpp_007ee78c,0x3b3,0,errorCode,
                             s_SystemClassTy___CreateObject_err_007eeac8,param_1,param_1);
  if (iVar2 != 0) {
    STLibraryBreakpoint();
  }
  RaiseInternalException(errorCode,0,s_E__Ourlib_Sapp_cpp_007ee78c,0x3b4);
  return 0;
}
