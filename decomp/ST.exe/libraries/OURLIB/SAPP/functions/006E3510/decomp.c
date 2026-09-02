
/* Recovered from embedded debug metadata:
   E:\Ourlib\Sapp.cpp
   AppClassTy::InitApp

   Statically linked library function [OURLIB_SAPP].
   Evidence: E:\Ourlib\Sapp.cpp
   Implementation is intentionally excluded from the LLM decompilation corpus. */

undefined4 __thiscall AppClassTy::InitApp(AppClassTy *this,HINSTANCE param_1)

{
  code *pcVar1;
  AppClassTy *context;
  int iVar2;
  int iVar3;
  undefined4 uVar4;
  DWORD DVar5;
  DArrayTy *pDVar6;
  int iVar7;
  InternalExceptionFrame local_50;
  AppClassTy *local_c;
  int local_8;

  local_50.previous = g_currentExceptionFrame;
  g_currentExceptionFrame = &local_50;
  local_c = this;
  iVar2 = Library::MSVCRT::__setjmp3(local_50.jumpBuffer,0);
  context = local_c;
  if (iVar2 != 0) {
    g_currentExceptionFrame = local_50.previous;
    iVar7 = ReportDebugMessage(s_E__Ourlib_Sapp_cpp_007ee78c,0x44,0,iVar2,&DAT_007a4ccc,
                               s_AppClassTy__InitApp_Error___007ee770);
    if (iVar7 == 0) {
      RaiseInternalException(iVar2,0,s_E__Ourlib_Sapp_cpp_007ee78c,0x45);
      return 0;
    }
    pcVar1 = (code *)swi(3);
    uVar4 = (*pcVar1)();
    return uVar4;
  }
  iVar2 = *(int *)local_c->field_0008;
  iVar7 = 0;
  local_8 = 0;
  do {
    if (iVar2 == 0) {
      DVar5 = timeGetTime();
      *(DWORD *)&context->field_0x18 = DVar5;
      g_hInstance_00856D70 = param_1;
      FUN_006e4290(context,0x1c,4,1,DAT_00856d6c);
      pDVar6 = Library::DKW::TBL::DArrayCreate((DArrayTy *)0x0,5,0xc,5);
      context->field_0010 = pDVar6;
      pDVar6 = Library::DKW::TBL::DArrayCreate((DArrayTy *)0x0,0x14,8,10);
      context->field_000C = pDVar6;
      pDVar6 = Library::DKW::TBL::DArrayCreate((DArrayTy *)0x0,0x14,0x20,10);
      context->field_0028 = pDVar6;
      pDVar6 = Library::DKW::TBL::DArrayCreate((DArrayTy *)0x0,0x14,0x20,10);
      context->field_002C = pDVar6;
      g_currentExceptionFrame = local_50.previous;
      return 1;
    }
    iVar2 = 0;
    if (0 < iVar7) {
      do {
        iVar3 = *(int *)(iVar7 + context->field_0008);
        if (*(int *)(context->field_0008 + iVar2 * 8) == iVar3) {
          iVar3 = ReportDebugMessage(s_E__Ourlib_Sapp_cpp_007ee78c,0x32,0,0,
                                     s_Two_types_with_id_____lX_007ee7a0,iVar3);
          if (iVar3 != 0) {
            pcVar1 = (code *)swi(3);
            uVar4 = (*pcVar1)();
            return uVar4;
          }
          RaiseInternalException
                    (-0x96,g_overwriteContext_007ED77C,s_E__Ourlib_Sapp_cpp_007ee78c,0x33);
        }
        iVar2 = iVar2 + 1;
      } while (iVar2 < local_8);
    }
    iVar7 = iVar7 + 8;
    local_8 = local_8 + 1;
    iVar2 = *(int *)(context->field_0008 + iVar7);
  } while( true );
}
