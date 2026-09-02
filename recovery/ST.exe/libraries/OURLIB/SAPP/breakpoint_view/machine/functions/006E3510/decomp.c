
/* Recovered from embedded debug metadata:
   E:\Ourlib\Sapp.cpp
   AppClassTy::InitApp

   Statically linked library function [OURLIB_SAPP].
   Evidence: E:\Ourlib\Sapp.cpp
   Implementation is intentionally excluded from the LLM decompilation corpus. */

undefined4 __thiscall AppClassTy::InitApp(AppClassTy *this,HINSTANCE param_1)

{
  AppClassTy *context;
  int iVar1;
  int iVar2;
  DWORD DVar3;
  DArrayTy *pDVar4;
  int iVar5;
  InternalExceptionFrame local_50;
  AppClassTy *local_c;
  int local_8;

  local_50.previous = g_currentExceptionFrame;
  g_currentExceptionFrame = &local_50;
  local_c = this;
  iVar1 = Library::MSVCRT::__setjmp3(local_50.jumpBuffer,0);
  context = local_c;
  if (iVar1 != 0) {
    g_currentExceptionFrame = local_50.previous;
    iVar5 = ReportDebugMessage(s_E__Ourlib_Sapp_cpp_007ee78c,0x44,0,iVar1,&DAT_007a4ccc,
                               s_AppClassTy__InitApp_Error___007ee770);
    if (iVar5 != 0) {
      STLibraryBreakpoint();
    }
    RaiseInternalException(iVar1,0,s_E__Ourlib_Sapp_cpp_007ee78c,0x45);
    return 0;
  }
  iVar5 = 0;
  local_8 = 0;
  iVar1 = *(int *)local_c->field_0008;
  while (iVar1 != 0) {
    iVar1 = 0;
    if (0 < iVar5) {
      do {
        iVar2 = *(int *)(iVar5 + context->field_0008);
        if (*(int *)(context->field_0008 + iVar1 * 8) == iVar2) {
          iVar2 = ReportDebugMessage(s_E__Ourlib_Sapp_cpp_007ee78c,0x32,0,0,
                                     s_Two_types_with_id_____lX_007ee7a0,iVar2);
          if (iVar2 != 0) {
            STLibraryBreakpoint();
          }
          RaiseInternalException
                    (-0x96,g_overwriteContext_007ED77C,s_E__Ourlib_Sapp_cpp_007ee78c,0x33);
        }
        iVar1 = iVar1 + 1;
      } while (iVar1 < local_8);
    }
    iVar5 = iVar5 + 8;
    local_8 = local_8 + 1;
    iVar1 = *(int *)(context->field_0008 + iVar5);
  }
  DVar3 = timeGetTime();
  *(DWORD *)&context->field_0x18 = DVar3;
  g_hInstance_00856D70 = param_1;
  FUN_006e4290(context,0x1c,4,1,DAT_00856d6c);
  pDVar4 = Library::DKW::TBL::DArrayCreate((DArrayTy *)0x0,5,0xc,5);
  context->field_0010 = pDVar4;
  pDVar4 = Library::DKW::TBL::DArrayCreate((DArrayTy *)0x0,0x14,8,10);
  context->field_000C = pDVar4;
  pDVar4 = Library::DKW::TBL::DArrayCreate((DArrayTy *)0x0,0x14,0x20,10);
  context->field_0028 = pDVar4;
  pDVar4 = Library::DKW::TBL::DArrayCreate((DArrayTy *)0x0,0x14,0x20,10);
  context->field_002C = pDVar4;
  g_currentExceptionFrame = local_50.previous;
  return 1;
}
