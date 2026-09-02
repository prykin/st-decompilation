
/* [STPrototypeApplier] Propagated return.
   Evidence: 006E5950 returns return of SystemClassTy::SendMessage @ 006E5965

   Statically linked library function [OURLIB_SAPP].
   Evidence: inferred static helper between nearest exact source anchors: e:\ourlib\sapp.cpp
   Implementation is intentionally excluded from the LLM decompilation corpus. */

int Library::Ourlib::SAPP::FUN_006e5950(int param_1)

{
  int iVar1;
  SystemClassTy *in_ECX;

  iVar1 = SystemClassTy::SendMessage(in_ECX,*(uint *)(param_1 + 0xc),*(int *)(param_1 + 8),param_1);
  return iVar1;
}
