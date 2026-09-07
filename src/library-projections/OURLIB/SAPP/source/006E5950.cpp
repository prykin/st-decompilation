#include "st/generated.hpp"
// LIBRARY_OURLIB_SAPP; reference only
#line 1 "recovery/ST.exe/libraries/OURLIB/SAPP/breakpoint_view/machine/functions/006E5950/decomp.c"

/* [STPrototypeApplier] Propagated return.
   Evidence: 006E5950 returns return of SystemClassTy::SendMessage @ 006E5965

   Statically linked library function [OURLIB_SAPP].
   Evidence: inferred static helper between nearest exact source anchors: e:\ourlib\sapp.cpp
   Implementation is intentionally excluded from the LLM decompilation corpus. */

int __stdcall st::fn_006E5950(int param_1)

{
  int iVar1;
  SystemClassTy *in_ECX;

  iVar1 = st::fn_006E5970(in_ECX,*(uint *)(param_1 + 0xc),*(int *)(param_1 + 8),param_1);
  return iVar1;
}
