
/* Recovered from embedded debug metadata:
   E:\Ourlib\Sapp.cpp
   SystemClassTy::InitSystem

   Statically linked library function [OURLIB_SAPP].
   Evidence: E:\Ourlib\Sapp.cpp
   Implementation is intentionally excluded from the LLM decompilation corpus. */

int __thiscall SystemClassTy::InitSystem(SystemClassTy *this)

{
  code *pcVar1;
  SystemClassTy *this_00;
  int iVar2;
  DArrayTy *pDVar3;
  int iVar4;
  InternalExceptionFrame local_4c;
  SystemClassTy *local_8;

  local_4c.previous = g_currentExceptionFrame;
  g_currentExceptionFrame = &local_4c;
  local_8 = this;
  iVar2 = Library::MSVCRT::__setjmp3(local_4c.jumpBuffer,0);
  if (iVar2 == 0) {
    pDVar3 = Library::DKW::TBL::DArrayCreate((DArrayTy *)0x0,0x14,8,0x14);
    this_00 = local_8;
    local_8->objects = pDVar3;
    pDVar3 = Library::DKW::TBL::DArrayCreate((DArrayTy *)0x0,0x14,0x20,10);
    this_00->messages = pDVar3;
    pDVar3 = Library::DKW::TBL::DArrayCreate((DArrayTy *)0x0,0x14,0x20,10);
    this_00->nextMessages = pDVar3;
    iVar2 = (*this_00->vtable->CreateSystemObjects)(this_00);
    if (iVar2 != 0) {
      RaiseInternalException(iVar2,g_overwriteContext_007ED77C,s_E__Ourlib_Sapp_cpp_007ee78c,0x364);
    }
    g_currentExceptionFrame = local_4c.previous;
    return 0;
  }
  g_currentExceptionFrame = local_4c.previous;
  iVar4 = ReportDebugMessage(s_E__Ourlib_Sapp_cpp_007ee78c,0x366,0,iVar2,&DAT_007a4ccc,
                             s_SystemClassTy__InitSystem_Error___007eea7c);
  if (iVar4 != 0) {
    pcVar1 = (code *)swi(3);
    iVar2 = (*pcVar1)();
    return iVar2;
  }
  RaiseInternalException(iVar2,0,s_E__Ourlib_Sapp_cpp_007ee78c,0x367);
  return iVar2;
}
