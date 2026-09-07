#include "st/generated.hpp"
// LIBRARY_OURLIB_SAPP; reference only
#line 1 "recovery/ST.exe/libraries/OURLIB/SAPP/breakpoint_view/machine/functions/006E5D90/decomp.c"

/* Recovered from embedded debug metadata:
   E:\Ourlib\Sapp.cpp
   SystemClassTy::Life

   Statically linked library function [OURLIB_SAPP].
   Evidence: E:\Ourlib\Sapp.cpp
   Implementation is intentionally excluded from the LLM decompilation corpus. */

int __thiscall st::fn_006E5D90(SystemClassTy *this)

{
  dword dVar1;
  SystemClassTy *this_00;
  int iVar2;
  DArrayTy *pDVar3;
  int iVar4;
  STMessage *pSVar5;
  undefined4 *puVar6;
  bool bVar7;
  InternalExceptionFrame local_70;
  undefined4 local_2c [8];

  SystemClassTy *local_c;
  int local_8;

  local_8 = 0;
  local_70.previous = g_currentExceptionFrame;
  g_currentExceptionFrame = &local_70;
  local_c = this;
  iVar2 = st::fn_0072D7F0(local_70.jumpBuffer,0);
  this_00 = local_c;
  if (iVar2 != 0) {
    g_currentExceptionFrame = local_70.previous;
    iVar4 = st::fn_006AD4D0("E:\\Ourlib\\Sapp.cpp",0x495,0,iVar2,DAT_007a4ccc,
                               "SystemClassTy::Life Error !");
    if (iVar4 != 0) {
      STLibraryBreakpoint();
    }
    st::fn_006A5E40(iVar2,0,"E:\\Ourlib\\Sapp.cpp",0x496);
    return iVar2;
  }
  pDVar3 = local_c->nextMessages;
  bVar7 = false;
  iVar2 = local_8;
  if (pDVar3->count != 0) {
    do {
      if (bVar7) {
        pSVar5 = (STMessage *)0x0;
      }
      else {
        pSVar5 = pDVar3->data;
      }
      iVar2 = (*this_00->vtable->SendMessage)(this_00,pSVar5);
      local_8 = iVar2;
      if (iVar2 == 0xffff) {
        st::fn_006A5E40
                  (0xffff,g_overwriteContext_007ED77C,"E:\\Ourlib\\Sapp.cpp",0x484);
      }
      st::fn_006B0C70(this_00->nextMessages,0);
      pDVar3 = this_00->nextMessages;
      bVar7 = pDVar3->count == 0;
    } while (!bVar7);
  }
  puVar6 = local_2c;
  for (iVar4 = 8; iVar4 != 0; iVar4 = iVar4 + -1) {
    *puVar6 = 0;
    puVar6 = puVar6 + 1;
  }
  STLibraryView<undefined4, 0x10>(local_2c) = 0;
  iVar4 = st::fn_006E5C70(this_00,STLibraryStackAddressWord<undefined4>(local_2c));
  if (iVar4 == 0xffff) {
    st::fn_006A5E40(0xffff,g_overwriteContext_007ED77C,"E:\\Ourlib\\Sapp.cpp",0x48a);
  }
  if (iVar2 == 0) {
    pDVar3 = this_00->messages;
    dVar1 = pDVar3->count;
    while (dVar1 != 0) {
      if (dVar1 == 0) {
        pSVar5 = (STMessage *)0x0;
      }
      else {
        pSVar5 = pDVar3->data;
      }
      iVar2 = (*this_00->vtable->SendMessage)(this_00,pSVar5);
      if (iVar2 == 0xffff) {
        g_currentExceptionFrame = local_70.previous;
        return 0xffff;
      }
      local_8 = iVar2;
      st::fn_006B0C70(this_00->messages,0);
      pDVar3 = this_00->messages;
      dVar1 = pDVar3->count;
    }
  }
  g_currentExceptionFrame = local_70.previous;
  return iVar2;
}
