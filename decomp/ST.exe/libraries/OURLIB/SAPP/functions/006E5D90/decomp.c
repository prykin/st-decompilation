
/* Recovered from embedded debug metadata:
   E:\Ourlib\Sapp.cpp
   SystemClassTy::Life

   Statically linked library function [OURLIB_SAPP].
   Evidence: E:\Ourlib\Sapp.cpp
   Implementation is intentionally excluded from the LLM decompilation corpus. */

int __thiscall SystemClassTy::Life(SystemClassTy *this)

{
  dword dVar1;
  code *pcVar2;
  SystemClassTy *this_00;
  int iVar3;
  DArrayTy *pDVar4;
  int iVar5;
  STMessage *pSVar6;
  undefined4 *puVar7;
  bool bVar8;
  InternalExceptionFrame local_70;
  undefined4 local_2c [4];
  undefined4 local_1c;
  SystemClassTy *local_c;
  int local_8;

  local_8 = 0;
  local_70.previous = g_currentExceptionFrame;
  g_currentExceptionFrame = &local_70;
  local_c = this;
  iVar3 = Library::MSVCRT::__setjmp3(local_70.jumpBuffer,0);
  this_00 = local_c;
  if (iVar3 != 0) {
    g_currentExceptionFrame = local_70.previous;
    iVar5 = ReportDebugMessage(s_E__Ourlib_Sapp_cpp_007ee78c,0x495,0,iVar3,&DAT_007a4ccc,
                               s_SystemClassTy__Life_Error___007eebb8);
    if (iVar5 == 0) {
      RaiseInternalException(iVar3,0,s_E__Ourlib_Sapp_cpp_007ee78c,0x496);
      return iVar3;
    }
    pcVar2 = (code *)swi(3);
    iVar3 = (*pcVar2)();
    return iVar3;
  }
  pDVar4 = local_c->nextMessages;
  bVar8 = false;
  iVar3 = local_8;
  if (pDVar4->count != 0) {
    do {
      if (bVar8) {
        pSVar6 = (STMessage *)0x0;
      }
      else {
        pSVar6 = pDVar4->data;
      }
      iVar3 = (*this_00->vtable->SendMessage)(this_00,pSVar6);
      local_8 = iVar3;
      if (iVar3 == 0xffff) {
        RaiseInternalException
                  (0xffff,g_overwriteContext_007ED77C,s_E__Ourlib_Sapp_cpp_007ee78c,0x484);
      }
      DArrayRemoveAt(this_00->nextMessages,0);
      pDVar4 = this_00->nextMessages;
      bVar8 = pDVar4->count == 0;
    } while (!bVar8);
  }
  puVar7 = local_2c;
  for (iVar5 = 8; iVar5 != 0; iVar5 = iVar5 + -1) {
    *puVar7 = 0;
    puVar7 = puVar7 + 1;
  }
  local_1c = 0;
  iVar5 = GetToAllObjects(this_00,local_2c);
  if (iVar5 == 0xffff) {
    RaiseInternalException(0xffff,g_overwriteContext_007ED77C,s_E__Ourlib_Sapp_cpp_007ee78c,0x48a);
  }
  if (iVar3 == 0) {
    pDVar4 = this_00->messages;
    dVar1 = pDVar4->count;
    while (dVar1 != 0) {
      if (dVar1 == 0) {
        pSVar6 = (STMessage *)0x0;
      }
      else {
        pSVar6 = pDVar4->data;
      }
      iVar3 = (*this_00->vtable->SendMessage)(this_00,pSVar6);
      if (iVar3 == 0xffff) {
        g_currentExceptionFrame = local_70.previous;
        return 0xffff;
      }
      local_8 = iVar3;
      DArrayRemoveAt(this_00->messages,0);
      pDVar4 = this_00->messages;
      dVar1 = pDVar4->count;
    }
  }
  g_currentExceptionFrame = local_70.previous;
  return iVar3;
}
