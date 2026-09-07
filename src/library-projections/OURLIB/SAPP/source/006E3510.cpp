#include "st/generated.hpp"
// LIBRARY_OURLIB_SAPP; reference only
#line 1 "recovery/ST.exe/libraries/OURLIB/SAPP/breakpoint_view/machine/functions/006E3510/decomp.c"

/* Recovered from embedded debug metadata:
   E:\Ourlib\Sapp.cpp
   AppClassTy::InitApp

   Statically linked library function [OURLIB_SAPP].
   Evidence: E:\Ourlib\Sapp.cpp
   Implementation is intentionally excluded from the LLM decompilation corpus. */

undefined4 __thiscall st::fn_006E3510(AppClassTy *this,HINSTANCE param_1)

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
  iVar1 = st::fn_0072D7F0(local_50.jumpBuffer,0);
  context = local_c;
  if (iVar1 != 0) {
    g_currentExceptionFrame = local_50.previous;
    iVar5 = st::fn_006AD4D0("E:\\Ourlib\\Sapp.cpp",0x44,0,iVar1,DAT_007a4ccc,
                               "AppClassTy::InitApp Error !");
    if (iVar5 != 0) {
      STLibraryBreakpoint();
    }
    st::fn_006A5E40(iVar1,0,"E:\\Ourlib\\Sapp.cpp",0x45);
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
          iVar2 = st::fn_006AD4D0("E:\\Ourlib\\Sapp.cpp",0x32,0,0,
                                     "Two types with id == %lX",iVar2);
          if (iVar2 != 0) {
            STLibraryBreakpoint();
          }
          st::fn_006A5E40
                    (-0x96,g_overwriteContext_007ED77C,"E:\\Ourlib\\Sapp.cpp",0x33);
        }
        iVar1 = iVar1 + 1;
      } while (iVar1 < local_8);
    }
    iVar5 = iVar5 + 8;
    local_8 = local_8 + 1;
    iVar1 = *(int *)(context->field_0008 + iVar5);
  }
  DVar3 = st::external_000000DA();
  STLibraryView<DWORD, 0x18>(*context) = DVar3;
  g_hInstance_00856D70 = param_1;
  st::fn_006E4290(context,0x1c,4,1,DAT_00856d6c);
  pDVar4 = st::fn_006AE290((DArrayTy *)0x0,5,0xc,5);
  STLibraryStoreWord<0x10>(*context,pDVar4);
  pDVar4 = st::fn_006AE290((DArrayTy *)0x0,0x14,8,10);
  STLibraryStoreWord<0xc>(*context,pDVar4);
  pDVar4 = st::fn_006AE290((DArrayTy *)0x0,0x14,0x20,10);
  STLibraryStoreWord<0x28>(*context,pDVar4);
  pDVar4 = st::fn_006AE290((DArrayTy *)0x0,0x14,0x20,10);
  STLibraryStoreWord<0x2c>(*context,pDVar4);
  g_currentExceptionFrame = local_50.previous;
  return 1;
}
