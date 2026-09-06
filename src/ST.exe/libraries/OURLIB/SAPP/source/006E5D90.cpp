#include "st/generated.hpp"
// LIBRARY_OURLIB_SAPP; reference only
#line 1 "decomp/ST.exe/libraries/OURLIB/SAPP/functions/006E5D90/decomp.c"

/* Recovered from embedded debug metadata:
   E:\Ourlib\Sapp.cpp
   SystemClassTy::Life

   Statically linked library function [OURLIB_SAPP].
   Evidence: E:\Ourlib\Sapp.cpp
   Implementation is intentionally excluded from the LLM decompilation corpus. */

int __thiscall st::fn_006E5D90(SystemClassTy *this)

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
  undefined4 local_2c [8];

  SystemClassTy *local_c;
  int local_8;

  local_8 = 0;
  local_70.previous = g_currentExceptionFrame;
  g_currentExceptionFrame = &local_70;
  local_c = this;
  iVar3 = st::fn_0072D7F0(local_70.jumpBuffer,0);
  this_00 = local_c;
  if (iVar3 != 0) {
    g_currentExceptionFrame = local_70.previous;
    iVar5 = st::fn_006AD4D0("E:\\Ourlib\\Sapp.cpp",0x495,0,iVar3,DAT_007a4ccc,
                               "SystemClassTy::Life Error !");
    if (iVar5 == 0) {
      st::fn_006A5E40(iVar3,0,"E:\\Ourlib\\Sapp.cpp",0x496);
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
        st::fn_006A5E40
                  (0xffff,g_overwriteContext_007ED77C,"E:\\Ourlib\\Sapp.cpp",0x484);
      }
      st::fn_006B0C70(this_00->nextMessages,0);
      pDVar4 = this_00->nextMessages;
      bVar8 = pDVar4->count == 0;
    } while (!bVar8);
  }
  puVar7 = local_2c;
  for (iVar5 = 8; iVar5 != 0; iVar5 = iVar5 + -1) {
    *puVar7 = 0;
    puVar7 = puVar7 + 1;
  }
  STLibraryView<undefined4, 0x10>(local_2c) = 0;
  iVar5 = st::fn_006E5C70(this_00,local_2c);
  if (iVar5 == 0xffff) {
    st::fn_006A5E40(0xffff,g_overwriteContext_007ED77C,"E:\\Ourlib\\Sapp.cpp",0x48a);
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
      st::fn_006B0C70(this_00->messages,0);
      pDVar4 = this_00->messages;
      dVar1 = pDVar4->count;
    }
  }
  g_currentExceptionFrame = local_70.previous;
  return iVar3;
}
