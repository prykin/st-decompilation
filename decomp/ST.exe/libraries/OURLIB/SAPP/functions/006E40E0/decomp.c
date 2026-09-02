
/* Recovered from embedded debug metadata:
   E:\Ourlib\Sapp.cpp
   AppClassTy::SendMessageToAllChild

   Statically linked library function [OURLIB_SAPP].
   Evidence: E:\Ourlib\Sapp.cpp
   Implementation is intentionally excluded from the LLM decompilation corpus. */

int __thiscall AppClassTy::SendMessageToAllChild(AppClassTy *this,int param_1,int param_2)

{
  code *pcVar1;
  AppClassTy *this_00;
  int iVar2;
  int iVar3;
  InternalExceptionFrame local_50;
  AppClassTy *local_c;
  int local_8;

  local_8 = 0;
  local_50.previous = g_currentExceptionFrame;
  g_currentExceptionFrame = &local_50;
  local_c = this;
  iVar2 = Library::MSVCRT::__setjmp3(local_50.jumpBuffer,0);
  this_00 = local_c;
  if (iVar2 != 0) {
    g_currentExceptionFrame = local_50.previous;
    iVar3 = ReportDebugMessage(s_E__Ourlib_Sapp_cpp_007ee78c,0x135,0,iVar2,&DAT_007a4ccc,
                               s_AppClassTy__SendMessageToAllChil_007ee8f8);
    if (iVar3 == 0) {
      RaiseInternalException(iVar2,0,s_E__Ourlib_Sapp_cpp_007ee78c,0x136);
      return 0xffff;
    }
    pcVar1 = (code *)swi(3);
    iVar2 = (*pcVar1)();
    return iVar2;
  }
  iVar2 = FUN_006e45a0(local_c,param_1);
  if ((iVar2 != 0) && (*(int *)(iVar2 + 8) != 0)) {
    iVar2 = SendMessageToAllSystemsInArr(this_00,*(int *)(iVar2 + 8),param_2);
    local_8 = 0;
    if (iVar2 != 0) {
      local_8 = iVar2;
      RaiseInternalException(iVar2,g_overwriteContext_007ED77C,s_E__Ourlib_Sapp_cpp_007ee78c,0x132);
      g_currentExceptionFrame = local_50.previous;
      return iVar2;
    }
  }
  g_currentExceptionFrame = local_50.previous;
  return local_8;
}
