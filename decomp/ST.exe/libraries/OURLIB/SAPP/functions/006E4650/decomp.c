
/* Recovered from embedded debug metadata:
   E:\Ourlib\Sapp.cpp
   AppClassTy::AddSystem

   Statically linked library function [OURLIB_SAPP].
   Evidence: E:\Ourlib\Sapp.cpp
   Implementation is intentionally excluded from the LLM decompilation corpus. */

int __thiscall AppClassTy::AddSystem(AppClassTy *this,int *param_1,int param_2)

{
  code *pcVar1;
  AppClassTy *this_00;
  int iVar2;
  AnonShape_006E45C0_FB272364 *pAVar3;
  int iVar4;
  InternalExceptionFrame local_78;
  undefined1 local_34 [12];
  undefined4 local_28;
  undefined4 local_24;
  undefined4 local_14;
  int *local_10;
  undefined4 local_c;
  AppClassTy *local_8;

  local_78.previous = g_currentExceptionFrame;
  g_currentExceptionFrame = &local_78;
  local_8 = this;
  iVar2 = Library::MSVCRT::__setjmp3(local_78.jumpBuffer,0);
  this_00 = local_8;
  if (iVar2 != 0) {
    g_currentExceptionFrame = local_78.previous;
    iVar4 = ReportDebugMessage(s_E__Ourlib_Sapp_cpp_007ee78c,0x1e9,0,iVar2,&DAT_007a4ccc,
                               s_AppClassTy__AddSystem_Error___007ee970);
    if (iVar4 == 0) {
      RaiseInternalException(iVar2,0,s_E__Ourlib_Sapp_cpp_007ee78c,0x1ea);
      return iVar2;
    }
    pcVar1 = (code *)swi(3);
    iVar2 = (*pcVar1)();
    return iVar2;
  }
  if (((param_2 != 0) &&
      (iVar2 = Library::Ourlib::SAPP::FUN_006e44e0(local_8,param_1[5]), iVar2 != 0)) &&
     (iVar2 = ReportDebugMessage(s_E__Ourlib_Sapp_cpp_007ee78c,0x1cf,0,0,
                                 s_AppClassTy__AddSystem_Warning___T_007ee990,param_1[5]),
     iVar2 != 0)) {
    pcVar1 = (code *)swi(3);
    iVar2 = (*pcVar1)();
    return iVar2;
  }
  pAVar3 = FUN_006e45a0(this_00,param_1[5]);
  if (pAVar3 == (AnonShape_006E45C0_FB272364 *)0x0) {
    param_1[7] = 0;
    local_14 = 1;
    local_10 = param_1;
    local_c = 0;
    Library::DKW::TBL::DArrayAppend((DArrayTy *)this_00->field_0010,&local_14);
    local_28 = 0xf;
    local_24 = 8;
    iVar2 = (**(code **)(*param_1 + 0x18))(local_34);
    if (iVar2 == 0) {
      g_currentExceptionFrame = local_78.previous;
      return 0;
    }
    iVar4 = 0x1e6;
  }
  else {
    if (*(int *)pAVar3 == 1) {
      g_currentExceptionFrame = local_78.previous;
      return 0;
    }
    *(undefined4 *)pAVar3 = 1;
    if (pAVar3->field_0008 != (DArrayTy *)0x0) {
      Library::Ourlib::SAPP::FUN_006e45c0(pAVar3);
    }
    local_28 = 0xf;
    local_24 = 8;
    iVar2 = (**(code **)(*param_1 + 0x18))(local_34);
    if (iVar2 == 0) {
      g_currentExceptionFrame = local_78.previous;
      return 0;
    }
    iVar4 = 0x1db;
  }
  RaiseInternalException(iVar2,g_overwriteContext_007ED77C,s_E__Ourlib_Sapp_cpp_007ee78c,iVar4);
  g_currentExceptionFrame = local_78.previous;
  return 0;
}
