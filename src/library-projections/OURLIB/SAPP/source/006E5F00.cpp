#include "st/generated.hpp"
// LIBRARY_OURLIB_SAPP; reference only
#line 1 "recovery/ST.exe/libraries/OURLIB/SAPP/breakpoint_view/machine/functions/006E5F00/decomp.c"

/* Recovered from embedded debug metadata:
   E:\Ourlib\Sapp.cpp
   SystemClassTy::GetMessage

   Statically linked library function [OURLIB_SAPP].
   Evidence: E:\Ourlib\Sapp.cpp
   Implementation is intentionally excluded from the LLM decompilation corpus.

   [STMessageHandlerApplier] Recovered common GetMessage envelope/signature.
   Evidence: family_entries=006E5F00; family_names=SystemClassTy::GetMessage; ret4=2;
   direct_offsets={10:1,14:1,18:0,1c:0} */

int __thiscall st::fn_006E5F00(SystemClassTy *this,STMessage *message)

{
  int errorCode;
  int iVar1;
  InternalExceptionFrame local_4c;
  StartSystemTy *local_8;

  local_4c.previous = g_currentExceptionFrame;
  g_currentExceptionFrame = &local_4c;
  local_8 = (StartSystemTy *)this;
  errorCode = st::fn_0072D7F0(local_4c.jumpBuffer,0);
  if (errorCode == 0) {
    if ((message->id == MESS_SYSTEMCLASSTY_000A) && ((message->arg0).u32 != 0)) {
      st::fn_006E56B0(local_8,(message->arg0).u32);
    }
    g_currentExceptionFrame = local_4c.previous;
    return 0;
  }
  g_currentExceptionFrame = local_4c.previous;
  iVar1 = st::fn_006AD4D0("E:\\Ourlib\\Sapp.cpp",0x4a5,0,errorCode,DAT_007a4ccc,
                             "SystemClassTy::GetMessage Error !");
  if (iVar1 != 0) {
    STLibraryBreakpoint();
  }
  st::fn_006A5E40(errorCode,0,"E:\\Ourlib\\Sapp.cpp",0x4a6);
  return errorCode;
}
