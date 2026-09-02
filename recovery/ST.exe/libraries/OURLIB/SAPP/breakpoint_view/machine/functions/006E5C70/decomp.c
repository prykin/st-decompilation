
/* Recovered from embedded debug metadata:
   E:\Ourlib\Sapp.cpp
   SystemClassTy::GetToAllObjects

   Statically linked library function [OURLIB_SAPP].
   Evidence: E:\Ourlib\Sapp.cpp
   Implementation is intentionally excluded from the LLM decompilation corpus. */

int __thiscall SystemClassTy::GetToAllObjects(SystemClassTy *this,undefined4 param_1)

{
  void **ppvVar1;
  SystemClassTy *pSVar2;
  int iVar3;
  void *pvVar4;
  int iVar5;
  DArrayTy *pDVar6;
  InternalExceptionFrame local_54;
  int local_10;
  uint local_c;
  SystemClassTy *local_8;

  local_54.previous = g_currentExceptionFrame;
  g_currentExceptionFrame = &local_54;
  local_8 = this;
  iVar3 = Library::MSVCRT::__setjmp3(local_54.jumpBuffer,0);
  pSVar2 = local_8;
  if (iVar3 != 0) {
    g_currentExceptionFrame = local_54.previous;
    FUN_006b98c0((int *)&local_8->field_000C,&local_10);
    iVar5 = ReportDebugMessage(s_E__Ourlib_Sapp_cpp_007ee78c,0x473,0,iVar3,&DAT_007a4ccc,
                               s_SystemClassTy__GetToAllObjects_E_007eeb90);
    if (iVar5 != 0) {
      STLibraryBreakpoint();
    }
    RaiseInternalException(iVar3,0,s_E__Ourlib_Sapp_cpp_007ee78c,0x474);
    return iVar3;
  }
  ppvVar1 = &local_8->field_000C;
  FUN_006b9910(ppvVar1,(int)&local_10);
  pDVar6 = pSVar2->objects;
  local_c = 0;
  if (pDVar6->count != 0) {
    if (pDVar6->count == 0) {
      pvVar4 = (void *)0x0;
      goto LAB_006e5cd8;
    }
    do {
      pvVar4 = (void *)(pDVar6->elementSize * local_c + (int)pDVar6->data);
LAB_006e5cd8:
      iVar3 = (**(code **)**(undefined4 **)((int)pvVar4 + 4))(param_1);
      if (iVar3 == 0xffff) {
        RaiseInternalException
                  (0xffff,g_overwriteContext_007ED77C,s_E__Ourlib_Sapp_cpp_007ee78c,0x46b);
      }
      pDVar6 = pSVar2->objects;
      local_c = local_c + 1;
    } while (local_c < pDVar6->count);
  }
  FUN_006b98c0((int *)ppvVar1,&local_10);
  g_currentExceptionFrame = local_54.previous;
  return 0;
}
