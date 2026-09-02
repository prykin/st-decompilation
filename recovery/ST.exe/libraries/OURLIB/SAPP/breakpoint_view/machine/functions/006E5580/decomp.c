
/* Recovered from embedded debug metadata:
   E:\Ourlib\Sapp.cpp
   SystemClassTy::CreateObject

   Statically linked library function [OURLIB_SAPP].
   Evidence: E:\Ourlib\Sapp.cpp
   Implementation is intentionally excluded from the LLM decompilation corpus. */

int __thiscall
SystemClassTy::CreateObject
          (SystemClassTy *this,STObjectTypeId param_1,undefined4 *param_2,int *param_3,
          undefined4 param_4,undefined4 param_5)

{
  int iVar1;
  undefined4 *puVar2;
  int iVar3;
  undefined4 *puVar4;
  InternalExceptionFrame local_6c;
  undefined4 local_28 [4];
  undefined4 local_18;
  undefined4 local_14;
  SystemClassTy *local_8;

  local_6c.previous = g_currentExceptionFrame;
  g_currentExceptionFrame = &local_6c;
  local_8 = this;
  iVar1 = Library::MSVCRT::__setjmp3(local_6c.jumpBuffer,0);
  if (iVar1 == 0) {
    puVar2 = (undefined4 *)_CreateObject(local_8,param_1,param_2,param_3,param_5);
    puVar4 = local_28;
    for (iVar1 = 8; iVar1 != 0; iVar1 = iVar1 + -1) {
      *puVar4 = 0;
      puVar4 = puVar4 + 1;
    }
    local_18 = 2;
    local_14 = param_4;
    iVar1 = (**(code **)*puVar2)(local_28);
    if (iVar1 == 0xffff) {
      RaiseInternalException(0xffff,g_overwriteContext_007ED77C,s_E__Ourlib_Sapp_cpp_007ee78c,0x3c1)
      ;
    }
    g_currentExceptionFrame = local_6c.previous;
    return 0;
  }
  g_currentExceptionFrame = local_6c.previous;
  iVar3 = ReportDebugMessage(s_E__Ourlib_Sapp_cpp_007ee78c,0x3c3,0,iVar1,&DAT_007a4ccc,
                             s_SystemClassTy__CreateObject_007eeb04);
  if (iVar3 != 0) {
    STLibraryBreakpoint();
  }
  RaiseInternalException(iVar1,0,s_E__Ourlib_Sapp_cpp_007ee78c,0x3c4);
  return iVar1;
}
