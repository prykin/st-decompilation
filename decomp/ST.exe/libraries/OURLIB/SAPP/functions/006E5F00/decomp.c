
/* Recovered from embedded debug metadata:
   E:\Ourlib\Sapp.cpp
   SystemClassTy::GetMessage

   Statically linked library function [OURLIB_SAPP].
   Evidence: E:\Ourlib\Sapp.cpp
   Implementation is intentionally excluded from the LLM decompilation corpus.

   [STMessageHandlerApplier] Recovered common GetMessage envelope/signature.
   Evidence: family_entries=006E5F00; family_names=SystemClassTy::GetMessage; ret4=2;
   direct_offsets={10:1,14:1,18:0,1c:0} */

int __thiscall SystemClassTy::GetMessage(SystemClassTy *this,STMessage *message)

{
  code *pcVar1;
  int iVar2;
  int iVar3;
  InternalExceptionFrame local_4c;
  StartSystemTy *local_8;

  local_4c.previous = g_currentExceptionFrame;
  g_currentExceptionFrame = &local_4c;
  local_8 = (StartSystemTy *)this;
  iVar2 = Library::MSVCRT::__setjmp3(local_4c.jumpBuffer,0);
  if (iVar2 == 0) {
    if ((message->id == MESS_SYSTEMCLASSTY_000A) && ((message->arg0).u32 != 0)) {
      StartSystemTy::sub_006E56B0(local_8,(message->arg0).u32);
    }
    g_currentExceptionFrame = local_4c.previous;
    return 0;
  }
  g_currentExceptionFrame = local_4c.previous;
  iVar3 = ReportDebugMessage(s_E__Ourlib_Sapp_cpp_007ee78c,0x4a5,0,iVar2,&DAT_007a4ccc,
                             s_SystemClassTy__GetMessage_Error___007eebd4);
  if (iVar3 != 0) {
    pcVar1 = (code *)swi(3);
    iVar2 = (*pcVar1)();
    return iVar2;
  }
  RaiseInternalException(iVar2,0,s_E__Ourlib_Sapp_cpp_007ee78c,0x4a6);
  return iVar2;
}
