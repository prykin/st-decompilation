#include "st/generated.hpp"
// LIBRARY_OURLIB_SAPP; reference only
#line 1 "decomp/ST.exe/libraries/OURLIB/SAPP/functions/006E3510/decomp.c"

/* Recovered from embedded debug metadata:
   E:\Ourlib\Sapp.cpp
   AppClassTy::InitApp

   Statically linked library function [OURLIB_SAPP].
   Evidence: E:\Ourlib\Sapp.cpp
   Implementation is intentionally excluded from the LLM decompilation corpus. */

undefined4 __thiscall st::fn_006E3510(AppClassTy *this,HINSTANCE param_1)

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
  iVar2 = st::fn_0072D7F0(local_50.jumpBuffer,0);
  context = local_c;
  if (iVar2 != 0) {
    g_currentExceptionFrame = local_50.previous;
    iVar7 = st::fn_006AD4D0("E:\\Ourlib\\Sapp.cpp",0x44,0,iVar2,DAT_007a4ccc,
                               "AppClassTy::InitApp Error !");
    if (iVar7 == 0) {
      st::fn_006A5E40(iVar2,0,"E:\\Ourlib\\Sapp.cpp",0x45);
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
      DVar5 = st::external_000000DA();
      STLibraryView<DWORD, 0x18>(*context) = DVar5;
      g_hInstance_00856D70 = param_1;
      st::fn_006E4290(context,0x1c,4,1,DAT_00856d6c);
      pDVar6 = st::fn_006AE290((DArrayTy *)0x0,5,0xc,5);
      STLibraryStoreWord<0x10>(*context,pDVar6);
      pDVar6 = st::fn_006AE290((DArrayTy *)0x0,0x14,8,10);
      STLibraryStoreWord<0xc>(*context,pDVar6);
      pDVar6 = st::fn_006AE290((DArrayTy *)0x0,0x14,0x20,10);
      STLibraryStoreWord<0x28>(*context,pDVar6);
      pDVar6 = st::fn_006AE290((DArrayTy *)0x0,0x14,0x20,10);
      STLibraryStoreWord<0x2c>(*context,pDVar6);
      g_currentExceptionFrame = local_50.previous;
      return 1;
    }
    iVar2 = 0;
    if (0 < iVar7) {
      do {
        iVar3 = *(int *)(iVar7 + context->field_0008);
        if (*(int *)(context->field_0008 + iVar2 * 8) == iVar3) {
          iVar3 = st::fn_006AD4D0("E:\\Ourlib\\Sapp.cpp",0x32,0,0,
                                     "Two types with id == %lX",iVar3);
          if (iVar3 != 0) {
            pcVar1 = (code *)swi(3);
            uVar4 = (*pcVar1)();
            return uVar4;
          }
          st::fn_006A5E40
                    (-0x96,g_overwriteContext_007ED77C,"E:\\Ourlib\\Sapp.cpp",0x33);
        }
        iVar2 = iVar2 + 1;
      } while (iVar2 < local_8);
    }
    iVar7 = iVar7 + 8;
    local_8 = local_8 + 1;
    iVar2 = *(int *)(context->field_0008 + iVar7);
  } while( true );
}
