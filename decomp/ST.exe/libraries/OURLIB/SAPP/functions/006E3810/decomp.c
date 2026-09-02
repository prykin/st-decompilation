
/* Recovered from embedded debug metadata:
   E:\Ourlib\Sapp.cpp
   AppClassTy::CreateObject

   Statically linked library function [OURLIB_SAPP].
   Evidence: E:\Ourlib\Sapp.cpp
   Implementation is intentionally excluded from the LLM decompilation corpus. */

int __thiscall AppClassTy::CreateObject(AppClassTy *this,STObjectTypeId param_1,undefined4 param_2)

{
  STObjectTypeId *pSVar1;
  STObjectTypeId *pSVar2;
  STObjectTypeId SVar3;
  code *pcVar4;
  AppClassTy *pAVar5;
  STObjectTypeId *pSVar6;
  int iVar7;
  InternalExceptionFrame local_54;
  undefined4 local_10;
  int local_c;
  AppClassTy *local_8;

  local_54.previous = g_currentExceptionFrame;
  g_currentExceptionFrame = &local_54;
  local_8 = this;
  local_c = Library::MSVCRT::__setjmp3(local_54.jumpBuffer,0);
  pAVar5 = local_8;
  if (local_c != 0) {
    g_currentExceptionFrame = local_54.previous;
    iVar7 = ReportDebugMessage(s_E__Ourlib_Sapp_cpp_007ee78c,0x8c,0,local_c,&DAT_007a4ccc,
                               s_AppClassTy__CreateObject_Error___007ee7d8);
    if (iVar7 != 0) {
      pcVar4 = (code *)swi(3);
      iVar7 = (*pcVar4)();
      return iVar7;
    }
    RaiseInternalException(-2,0,s_E__Ourlib_Sapp_cpp_007ee78c,0x8d);
    return 0;
  }
  pSVar2 = (STObjectTypeId *)local_8->field_0008;
  if (pSVar2 == (STObjectTypeId *)0x0) {
    RaiseInternalException(-4,g_overwriteContext_007ED77C,s_E__Ourlib_Sapp_cpp_007ee78c,0x7e);
  }
  else {
    iVar7 = 0;
    SVar3 = *pSVar2;
    pSVar6 = pSVar2;
    while (SVar3 != ST_OBJECT_TYPE_END) {
      if (SVar3 == param_1) {
        local_c = (*(code *)pSVar2[iVar7 * 2 + 1])();
        break;
      }
      pSVar1 = pSVar6 + 2;
      pSVar6 = pSVar6 + 2;
      iVar7 = iVar7 + 1;
      SVar3 = *pSVar1;
    }
  }
  if (local_c == 0) {
    iVar7 = ReportDebugMessage(s_E__Ourlib_Sapp_cpp_007ee78c,0x80,0,0,
                               s_Not_found_function_for_creating_o_007ee7fc,param_1,param_1);
    if (iVar7 != 0) {
      pcVar4 = (code *)swi(3);
      iVar7 = (*pcVar4)();
      return iVar7;
    }
    RaiseInternalException(-0x34,g_overwriteContext_007ED77C,s_E__Ourlib_Sapp_cpp_007ee78c,0x81);
  }
  if (*(int *)(local_c + 8) == 0) {
    local_10 = param_2;
    *(STObjectTypeId *)(local_c + 4) = param_1;
    *(undefined4 *)(local_c + 8) = pAVar5->field_0004;
    pAVar5->field_0004 = pAVar5->field_0004 + 1;
    *(AppClassTy **)(local_c + 0x10) = pAVar5;
  }
  Library::DKW::TBL::DArrayAppend((DArrayTy *)pAVar5->field_000C,&local_10);
  g_currentExceptionFrame = local_54.previous;
  return local_c;
}
