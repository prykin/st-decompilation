#include "st/generated.hpp"
// LIBRARY_OURLIB_SAPP; reference only
#line 1 "recovery/ST.exe/libraries/OURLIB/SAPP/breakpoint_view/machine/functions/006E44E0/decomp.c"

/* Statically linked library function [OURLIB_SAPP].
   Evidence: inferred static helper between nearest exact source anchors: e:\ourlib\sapp.cpp
   Implementation is intentionally excluded from the LLM decompilation corpus. */

int __thiscall st::fn_006E44E0(void *this,int param_1)

{
  int iVar1;
  int iVar2;
  AnonShape_006E4480_50BB219F local_10;

  iVar2 = 0;
  *(undefined4 *)(*(int *)((int)this + 0x10) + 4) = 0;
  iVar1 = st::fn_006B1190(*(DArrayTy **)((int)this + 0x10),(byte *)&local_10);
  while (((-1 < iVar1 && (iVar2 = STLibraryRead<uint, 0x4>(local_10), *(int *)(STLibraryRead<uint, 0x4>(local_10) + 0x14) != param_1)) &&
         (iVar2 = st::fn_006E4480(&local_10,param_1), iVar2 == 0))) {
    iVar1 = st::fn_006B1190(*(DArrayTy **)((int)this + 0x10),(byte *)&local_10);
  }
  return iVar2;
}
