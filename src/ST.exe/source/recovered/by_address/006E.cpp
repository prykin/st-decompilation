#include "st/generated.hpp"
// Generated translation unit: source/recovered/by_address/006E.cpp

// 006E1440 FUN_006e1440
#line 4 "decomp/ST.exe/functions/006E1440/decomp.c"
/* [STReturnSemanticsApplier] ignored_eax_void.
   Evidence: all observed direct callers ignore the return register (ignored=2, used=0), and
   decompilation contains no value return */

void __thiscall st::fn_006E1440(void *this)

{
  alignas(4) byte st_stack_frame[20];

  /* ST_PSEUDO[unresolved_register_input]: candidate live-in register: verify boundary, SEH/setjmp ABI, or convention */
  int *in_stack_00000014;
  /* ST_PSEUDO[unresolved_register_input]: candidate live-in register: verify boundary, SEH/setjmp ABI, or convention */
  int *in_stack_00000018;
  /* ST_PSEUDO[unresolved_register_input]: candidate live-in register: verify boundary, SEH/setjmp ABI, or convention */
  int *in_stack_0000001c;

  /* ST_PSEUDO[unresolved_register_input]: candidate live-in register: verify boundary, SEH/setjmp ABI, or convention */
  st::fn_006E1320
            (static_cast<ST3DSMAPContext *>(this),reinterpret_cast<double *>((st_stack_frame + 8)),reinterpret_cast<double *>((st_stack_frame + 16)),in_stack_00000014,
             in_stack_00000018,in_stack_0000001c);
  return;
}

// 006E2B60 FUN_006e2b60
#line 4 "decomp/ST.exe/functions/006E2B60/decomp.c"
void __thiscall
st::fn_006E2B60(void *this,AnonShape_006E2B60_E36B924C *param_1,int param_2,int param_3,int *param_4)

{
  int iVar1;
  byte *pbVar2;
  int local_c;
  int local_8;

  pbVar2 = param_1->field_0028;
  iVar1 = 0;
  local_8 = 0;
  local_c = 0;
  if (0 < param_1->field_0024) {
    do {
      if ((STField<byte>(this,0xac) & *pbVar2) != 0) {
        st::fn_006E2C30(this,(int *)((uint)pbVar2[1] * 0x10 + param_2));
        st::fn_006E2C30(this,(int *)((uint)pbVar2[2] * 0x10 + param_2));
        st::fn_006E2C30(this,(int *)((uint)pbVar2[3] * 0x10 + param_2));
        *(undefined1 *)(local_8 + param_3) = (undefined1)local_c;
        iVar1 = local_8 + 1;
        local_8 = iVar1;
      }
      pbVar2 = pbVar2 + 0x1c;
      local_c = local_c + 1;
    } while (local_c < param_1->field_0024);
    *param_4 = iVar1;
    return;
  }
  *param_4 = 0;
  return;
}

// 006E2D50 FUN_006e2d50
#line 4 "decomp/ST.exe/functions/006E2D50/decomp.c"
/* [STReturnSemanticsApplier] ignored_eax_void.
   Evidence: all observed direct callers ignore the return register (ignored=2, used=0, unknown=0),
   and decompilation contains no value return */

void __stdcall st::fn_006E2D50(int *param_1,int *param_2,int param_3,int param_4,int param_5,int param_6)

{
  int iVar1;
  bool bVar2;
  int iVar3;
  int *piVar6;
  int *piVar7;
  int *piVar6_mg3;
  int *piVar4;
  int *piVar7_mg3;
  int *temp_103fa829f3ca;
  int *piVar5;
  int *temp_103f510114be;

  if (param_2 < param_1) {
    /* ST_PSEUDO[stack_slot_reuse]: compiler reused a dead incoming argument slot; split the post-write lifetime into a local variable */
    param_2 = (int *)((int)param_2 + param_4 * 2 + (param_5 + -1) * param_3 + -2);
    /* ST_PSEUDO[stack_slot_reuse]: compiler reused a dead incoming argument slot; split the post-write lifetime into a local variable */
    param_1 = (int *)((int)param_1 + param_4 * 2 + (param_5 + -1) * param_3 + -2);
    while (0 < param_5) {
      if (param_6 < 1) {
        iVar3 = param_4;
        piVar6 = param_2;
        piVar7 = param_1;
        if (((uint)param_1 & 2) != 0) {
          piVar6 = (int *)((int)param_2 + -2);
          *(short *)param_1 = (short)*param_2 + (short)param_6;
          piVar7 = (int *)((int)param_1 + -2);
          iVar3 = param_4 + -1;
          if (iVar3 == 0 || param_4 < 1) goto cf_continue_loop_006E2F66;
        }
        piVar6 = (int *)((int)piVar6 + -2);
        piVar7 = (int *)((int)piVar7 + -2);
        while (bVar2 = 1 < iVar3, iVar3 = iVar3 + -2, bVar2) {
          iVar1 = *piVar6;
          piVar6 = piVar6 + -1;
          *piVar7 = iVar1 - CONCAT22(-(short)param_6,-(short)param_6);
          piVar7 = piVar7 + -1;
        }
        if (iVar3 == -1) {
          STField<short>(piVar7,2) = STField<short>(piVar6,2) + (short)param_6;
        }
      }
      else {
        iVar3 = param_4;
        piVar4 = param_2;
        piVar5 = param_1;
        if (((uint)param_1 & 2) != 0) {
          piVar4 = (int *)((int)param_2 + -2);
          *(short *)param_1 = (short)*param_2 + (short)param_6;
          piVar5 = (int *)((int)param_1 + -2);
          iVar3 = param_4 + -1;
          if (iVar3 == 0 || param_4 < 1) goto cf_continue_loop_006E2F66;
        }
        piVar6 = (int *)((int)piVar4 + -2);
        piVar7 = (int *)((int)piVar5 + -2);
        while (bVar2 = 1 < iVar3, iVar3 = iVar3 + -2, bVar2) {
          iVar1 = *piVar6;
          piVar6 = piVar6 + -1;
          *piVar7 = iVar1 + CONCAT22((short)param_6,(short)param_6);
          piVar7 = piVar7 + -1;
        }
        if (iVar3 == -1) {
          STField<short>(piVar7,2) = STField<short>(piVar6,2) + (short)param_6;
        }
      }
cf_continue_loop_006E2F66:
      param_2 = (int *)((int)param_2 - param_3);
      param_1 = (int *)((int)param_1 - param_3);
      /* ST_PSEUDO[stack_slot_reuse]: compiler reused a dead incoming argument slot; split the post-write lifetime into a local variable */
      param_5 = param_5 + -1;
    }
  }
  else {
    while (0 < param_5) {
      if (param_6 < 1) {
        temp_103fa829f3ca = param_2;
        temp_103f510114be = param_1;
        iVar3 = param_4;
        if (((uint)param_1 & 2) != 0) {
          temp_103fa829f3ca = (int *)((int)param_2 + 2);
          *(short *)param_1 = (short)*param_2 + (short)param_6;
          temp_103f510114be = (int *)((int)param_1 + 2);
          iVar3 = param_4 + -1;
          if (iVar3 == 0 || param_4 < 1) goto cf_continue_loop_006E2E31;
        }
        while (1 < iVar3) {
          *temp_103f510114be = *temp_103fa829f3ca - CONCAT22(-(short)param_6,-(short)param_6);
          temp_103fa829f3ca = temp_103fa829f3ca + 1;
          temp_103f510114be = temp_103f510114be + 1;
          iVar3 = iVar3 + -2;
        }
        if (iVar3 + -2 == -1) {
          *(short *)temp_103f510114be = (short)*temp_103fa829f3ca + (short)param_6;
        }
      }
      else {
        piVar6_mg3 = param_2;
        piVar7_mg3 = param_1;
        iVar3 = param_4;
        if (((uint)param_1 & 2) != 0) {
          piVar6_mg3 = (int *)((int)param_2 + 2);
          *(short *)param_1 = (short)*param_2 + (short)param_6;
          piVar7_mg3 = (int *)((int)param_1 + 2);
          iVar3 = param_4 + -1;
          if (iVar3 == 0 || param_4 < 1) goto cf_continue_loop_006E2E31;
        }
        while (1 < iVar3) {
          *piVar7_mg3 = *piVar6_mg3 + CONCAT22((short)param_6,(short)param_6);
          piVar6_mg3 = piVar6_mg3 + 1;
          piVar7_mg3 = piVar7_mg3 + 1;
          iVar3 = iVar3 + -2;
        }
        if (iVar3 + -2 == -1) {
          *(short *)piVar7_mg3 = (short)*piVar6_mg3 + (short)param_6;
        }
      }
cf_continue_loop_006E2E31:
      param_2 = (int *)((int)param_2 + param_3);
      param_1 = (int *)((int)param_1 + param_3);
      param_5 = param_5 + -1;
    }
  }
  return;
}

// 006E3450 FUN_006e3450
#line 4 "decomp/ST.exe/functions/006E3450/decomp.c"
/* [STAbiConsistencyApplier] full_eax_return target=return:-1: return=/int Evidence: all observed
   callers consume full EAX (3), none consume AL/AX, and every RET path defines full EAX; generic
   void/unsized transport requires at least two callers; sites=006E3A70 @ 006E3A83 -> unknown:
   terminal before explicit accumulator kill | 006E3A90 @ 006E3AA1 -> read as EAX on every CFG path
   | 006E5360 @ 006E5373 -> read as EAX on every CFG path | 006E5380 @ 006E5391 -> read as EAX on
   every CFG path */

int __cdecl st::fn_006E3450(DArrayTy *param_1,int param_2,int *param_3,undefined4 *param_4)

{
  uint uVar1;
  void *pvVar2;
  int iVar3;

  iVar3 = 0;
  if (param_2 == 0) {
    return -4;
  }
  param_1->iteratorIndex = 0;
  while( true ) {
    uVar1 = param_1->iteratorIndex;
    if (param_1->count <= uVar1) {
      return -4;
    }
    pvVar2 = DArrayAt<void>(param_1, uVar1);
    param_1->iteratorIndex = uVar1 + 1;
    if (pvVar2 == nullptr) break;
    if (*(int *)(STField<int>(pvVar2,4) + 8) == param_2) {
      if (param_3 != nullptr) {
        *param_3 = iVar3;
      }
      if (param_4 != nullptr) {
        *param_4 = STField<undefined4>(pvVar2,4);
      }
      return 0;
    }
    iVar3 = iVar3 + 1;
  }
  return -4;
}

// 006E3680 FUN_006e3680
#line 4 "decomp/ST.exe/functions/006E3680/decomp.c"
/* [STTypeFamilyApplier] EXACT_ANONYMOUS_LAYOUT.
   Evidence: exact anonymous structure fingerprint shared across functions

   [STReturnSemanticsApplier] ignored_eax_void.
   Evidence: all observed direct callers ignore the return register (ignored=3, used=0), and
   decompilation contains no value return */

void __stdcall st::fn_006E3680(DArrayTy *param_1)

{
  uint uVar1;
  void *pvVar2;

  param_1->iteratorIndex = 0;
  while( true ) {
    uVar1 = param_1->iteratorIndex;
    if (param_1->count <= uVar1) {
      return;
    }
    pvVar2 = DArrayAt<void>(param_1, uVar1);
    param_1->iteratorIndex = uVar1 + 1;
    if (pvVar2 == nullptr) break;
    if (STField<DArrayTy *>(pvVar2,8) != nullptr) {
      st::fn_006E3680(STField<DArrayTy *>(pvVar2,8));
      st::fn_006AE110(STField<DArrayTy *>(pvVar2,8));
      STField<undefined4>(pvVar2,8) = 0;
    }
  }
  return;
}

// 006E3A90 FUN_006e3a90
#line 4 "decomp/ST.exe/functions/006E3A90/decomp.c"
/* [STReturnSemanticsApplier] typed_machine_return.
   Evidence: every reachable RET carries one identical concrete 32-bit type from an exact typed
   global load or trusted call return; stores and tests preserve that EAX value; machine CFG audit:
   used=1, ignored=0, unknown=0 */

int __thiscall st::fn_006E3A90(void *this,int param_1,undefined4 *param_2)

{
  int iVar1;


  iVar1 = st::fn_006E3450(STField<DArrayTy *>(this,0xc),param_1,nullptr,param_2);
  return iVar1;
}

// 006E3DB0 FUN_006e3db0
#line 4 "decomp/ST.exe/functions/006E3DB0/decomp.c"
/* [STPrototypeApplier] Propagated return.
   Evidence: 006E3DB0 returns return of AppClassTy::SendMessage @ 006E3DC5
   [STAbiConsistencyApplier] ecx_context_register target=function:-1: prototype=int __stdcall
   FUN_006e3db0(AppClassTy * context, int param_2) previous_return_type=/int Evidence: incoming ECX
   reaches only unadjusted __thiscall receivers of /AppClassTy; receiver_calls=1; exact RET purge=4
   matches declared stack bytes=4; sites=006E3DBF -> AppClassTy::SendMessage receiver=/AppClassTy */

int __stdcall st::fn_006E3DB0(AppClassTy *context,RecoveredRecord_006E3DB0_0F66DDCF *param_2)

{
  int iVar1;


  iVar1 = st::fn_006E3DD0(context,param_2->field_000C,param_2->field_0008,param_2);
  return iVar1;
}

// 006E4290 FUN_006e4290
#line 4 "decomp/ST.exe/functions/006E4290/decomp.c"
/* [STPrototypeApplier] Propagated return.
   Evidence: 006E4290 returns return of AppClassTy::AddDecodeMessage @ 006E42BA
   [STAbiConsistencyApplier] ecx_context_register target=function:-1: prototype=int __stdcall
   FUN_006e4290(AppClassTy * context, undefined4 param_2, undefined4 param_3, undefined4 param_4,
   undefined4 param_5) previous_return_type=/int Evidence: incoming ECX reaches only unadjusted
   __thiscall receivers of /AppClassTy; receiver_calls=1; exact RET purge=16 matches declared stack
   bytes=16; sites=006E42B2 -> AppClassTy::AddDecodeMessage receiver=/AppClassTy */

int __stdcall st::fn_006E4290(AppClassTy *context,undefined4 param_2,undefined4 param_3,undefined4 param_4,
                undefined4 param_5)

{
  int iVar1;
  uint local_14;
  uint local_10;
  uint local_c;
  uint local_8;
  local_14 = param_2;
  local_c = param_4;
  local_10 = param_3;
  local_8 = param_5;

  iVar1 = st::fn_006E41D0(context,&local_14);
  return iVar1;
}

// 006E4340 FUN_006e4340
#line 4 "decomp/ST.exe/functions/006E4340/decomp.c"
/* [STPrototypeApplier] Propagated parameter 1.
   Evidence: 006E4340 -> 006E42C0 @ 006E4362

   [STReturnSemanticsApplier] ignored_eax_void.
   Evidence: all observed direct callers ignore the return register (ignored=4, used=0, unknown=0),
   and decompilation contains no value return */

void __thiscall
st::fn_006E4340(void *this,int *param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  int *local_14;
  uint local_10;
  uint local_c;
  uint local_8;
  local_14 = param_1;
  local_c = param_3;
  local_10 = param_2;
  local_8 = param_4;
  st::fn_006E42C0(this,reinterpret_cast<int *>(&local_14));
  return;
}

// 006E45A0 FUN_006e45a0
#line 4 "decomp/ST.exe/functions/006E45A0/decomp.c"
/* [STPrototypeApplier] Propagated return.
   Evidence: 006E45A0 returns return of FUN_006e4540 @ 006E45B1 */

int __thiscall st::fn_006E45A0(void *this,int param_1)

{
  int iVar1;

  iVar1 = st::fn_006E4540(STField<DArrayTy *>(this,0x10),param_1);
  return iVar1;
}

// 006E4620 FUN_006e4620
#line 4 "decomp/ST.exe/functions/006E4620/decomp.c"
undefined4 __thiscall st::fn_006E4620(void *this,RecoveredRecord_006E4620_6462A208 *param_1)

{
  AnonShape_006E45C0_FB272364 *pAVar1;

  /* ST_CALLSITE[006E462F]: CALL 0x006e45a0; direct=006E45A0 FUN_006e45a0; [STCallResultViewApplier] readability_validated; exact direct-call result=pointer:/SubmarineTitans/Recovered/PointerShapes/AnonShape_006E45C0_FB272364; signature=__thiscall;pointer:/SubmarineTitans/Recovered/PointerShapes/AnonShape_006E45C0_FB272364;pointer:/void;/int */
  pAVar1 = st::pointer_boundary_cast<AnonShape_006E45C0_FB272364 *>(st::fn_006E45A0(this,param_1->field_0014));

  st::fn_006E45C0(pAVar1);
  return 0;
}

// 006E4B80 FUN_006e4b80
#line 4 "decomp/ST.exe/functions/006E4B80/decomp.c"
/* [STReturnSemanticsApplier] ignored_eax_void.
   Evidence: all observed direct callers ignore the return register (ignored=6, used=0, unknown=0),
   and decompilation contains no value return */

void __thiscall st::fn_006E4B80(void *this,RecoveredRecord_006E4B80_A7B295CE *param_1)

{
  int *piVar1;

  /* ST_CALLSITE[006E4B8F]: CALL 0x006e45a0; direct=006E45A0 FUN_006e45a0; [STCallResultViewApplier] readability_validated; exact direct-call result=pointer:/int; signature=__thiscall;pointer:/int;pointer:/void;/int */
  piVar1 = st::pointer_boundary_cast<int *>(st::fn_006E45A0(this,param_1->field_0014));
  if (piVar1 != nullptr) {
    st::fn_006E4BB0(piVar1);
  }
  return;
}

// 006E4C30 FUN_006e4c30
#line 4 "decomp/ST.exe/functions/006E4C30/decomp.c"
void __thiscall st::fn_006E4C30(void *this,RecoveredRecord_006E4C30_151FBAE9 *param_1)

{
  int iVar1;
  uint uVar2;
  int iVar3;
  int *piVar4;


  iVar3 = st::fn_006E45A0(this,param_1->field_0014);
  if ((iVar3 != 0) && (STField<int>(iVar3,0x8) != 0)) {
    *(undefined4 *)(STField<int>(iVar3,0x8) + 4) = 0;
    while( true ) {
      iVar1 = STField<int>(iVar3,0x8);
      uVar2 = STField<uint>(iVar1,0x4);
      if (STField<uint>(iVar1,0xC) <= uVar2) break;
      piVar4 = (int *)(STField<int>(iVar1,0x8) * uVar2 + STField<int>(iVar1,0x1C));
      STField<uint>(iVar1,0x4) = uVar2 + 1;
      if (piVar4 == nullptr) {
        return;
      }
      st::fn_006E4BB0(piVar4);
    }
  }
  return;
}

// 006E4D20 FUN_006e4d20
#line 4 "decomp/ST.exe/functions/006E4D20/decomp.c"
/* [STReturnSemanticsApplier] ignored_eax_void.
   Evidence: all observed direct callers ignore the return register (ignored=2, used=0), and
   decompilation contains no value return

   [STPrototypeApplier] Propagated parameter 1.
   Evidence: 00578370 -> 006E4D20 @ 00578398; data at 00811644 | 006E4D20 -> 006E4C90 @ 006E4D2B */

void __thiscall st::fn_006E4D20(void *this,DebugSystemC *param_1)

{
  st::fn_006E4C90(param_1,STField<DArrayTy *>(this,0x10));
  return;
}

// 006E4D40 FUN_006e4d40
#line 4 "decomp/ST.exe/functions/006E4D40/decomp.c"
/* [STPrototypeApplier] Propagated return.
   Evidence: 006E4D40 returns literal 65535 at 006E4D59 @ 006E4D5F
   [STAbiConsistencyApplier] full_eax_return target=return:-1: return=/int Evidence: all observed
   callers consume full EAX (14), none consume AL/AX, and every RET path defines full EAX; generic
   void/unsized transport requires at least two callers; sites=00495750 @ 00495784 -> read as EAX on
   every CFG path | 00495750 @ 004957AC -> killed on every CFG path | 00495980 @ 00495BEC -> killed
   on every CFG path | 00495980 @ 00495CD7 -> read as EAX on every CFG path | 0052BF00 @ 0052C5D7 ->
   read as EAX on every CFG path | 00577440 @ 00577450 -> read as EAX on every CFG path | 006E3DD0 @
   006E3E68 -> read as EAX on every CFG path | 006E3DD0 @ 006E3F22 -> read as EAX on every CFG path
   | 006E5970 @ 006E5A20 -> read as EAX on every CFG path | 006E5970 @ 006E5A45 -> read as EAX;
   remaining paths kill EAX | 00723420 @ 00723586 -> read as EAX on every CFG path | 00723420 @
   007235C1 -> read as EAX on every CFG path | 007244B0 @ 007246A3 -> read as EAX on every CFG path
   | 007244B0 @ 00724719 -> read as EAX on every CFG path | 0072B780 @ 0072B7EB -> read as EAX on
   every CFG path | 0072B780 @ 0072B838 -> read as EAX on every CFG path */

int __thiscall st::fn_006E4D40(void *this,RecoveredRecord_006E4D40_7C2E54EF *param_1)

{
  int *piVar1;

  /* ST_CALLSITE[006E4D4A]: CALL 0x006e45a0; direct=006E45A0 FUN_006e45a0; [STCallResultViewApplier] readability_validated; exact direct-call result=pointer:/int; signature=__thiscall;pointer:/int;pointer:/void;/int */
  piVar1 = st::pointer_boundary_cast<int *>(st::fn_006E45A0(this,param_1->field_0014));
  if (piVar1 != nullptr) {
    return *piVar1;
  }
  return 0xffff;
}

// 006E4FA0 FUN_006e4fa0
#line 1 "decomp/ST.exe/functions/006E4FA0/decomp.c"

/* [STPrototypeApplier] Propagated parameter 0.
   Evidence: 006E4FA0 -> EXTERNAL:00000050 @ 006E4FA7 */

void __stdcall st::fn_006E4FA0(DWORD dwMilliseconds)

{
  /* ST_CALLSITE[006E4FA7]: CALL dword ptr [0x0085bc6c] */
  st::external_00000050(dwMilliseconds);
  return;
}

// 006E52D0 FUN_006e52d0
#line 4 "decomp/ST.exe/functions/006E52D0/decomp.c"
void __fastcall st::fn_006E52D0(AnonShape_006E52D0_AF06BCD2 *param_1)

{
  int iVar1;
  uint *puVar2;
  int iVar3;
  byte local_24 [16];
  uint local_14;
  iVar3 = param_1->field_0010;
  if (iVar3 != 0) {
    iVar1 = STField<int>(iVar3,0xC);
    while (iVar1 != 0) {
      local_14 = 3;
      if (STField<int>(iVar3,0xC) == 0) {
        iVar3 = 0;
      }
      else {
        iVar3 = STField<int>(iVar3,0x1C);
      }
      puVar2 = *(undefined4 **)(iVar3 + 4);
      /* ST_CALLSITE[006E5309]: CALL dword ptr [EAX]; [STIndirectCallsiteApplier] exact slot 0x0; mode=structural-presentation; signature=__thiscall;/void;pointer:/void;/undefined4 */
      STStructuralVirtualCall<void>(puVar2, 0x0, local_24);
      st::fn_006B0C70((DArrayTy *)param_1->field_0010,0);
      st::fn_006E3970(param_1->field_0018,puVar2[2]);
      iVar3 = param_1->field_0010;
      iVar1 = STField<int>(iVar3,0xC);
    }
    param_1->field_000C = 0;
    st::fn_006AE110((DArrayTy *)param_1->field_0010);
    param_1->field_0010 = 0;
  }
  if ((DArrayTy *)param_1->field_0004 != 0) {
    st::fn_006AE110((DArrayTy *)param_1->field_0004);
    param_1->field_0004 = 0;
  }
  if ((DArrayTy *)param_1->field_0008 != 0) {
    st::fn_006AE110((DArrayTy *)param_1->field_0008);
    param_1->field_0008 = 0;
  }
  return;
}

// 006E5380 FUN_006e5380
#line 4 "decomp/ST.exe/functions/006E5380/decomp.c"
/* [STReturnSemanticsApplier] typed_machine_return.
   Evidence: every reachable RET carries one identical concrete 32-bit type from an exact typed
   global load or trusted call return; stores and tests preserve that EAX value; machine CFG audit:
   used=1, ignored=0, unknown=0 */

int __thiscall st::fn_006E5380(void *this,int param_1,undefined4 *param_2)

{
  int iVar1;


  iVar1 = st::fn_006E3450(STField<DArrayTy *>(this,0x10),param_1,nullptr,param_2);
  return iVar1;
}

// 006E5670 FUN_006e5670
#line 4 "decomp/ST.exe/functions/006E5670/decomp.c"
void __thiscall
st::fn_006E5670(void *this,undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  /* ST_CALLSITE[006E5687]: CALL dword ptr [EAX + 0x8]; [STIndirectCallsiteApplier] exact slot 0x8; mode=structural-presentation; signature=__thiscall;/undefined4;pointer:/void;/undefined4;/undefined4;/undefined4;/undefined4;/undefined4;/undefined4 */
  /* ST_PSEUDO[raw_indirect_call]: expected typed vtable or function-table callback call with the machine-proven calling convention */
  (**(code **)(*(int *)this + 8))(param_1,param_2,param_3,0,param_4);
  return;
}

// 006E5690 FUN_006e5690
#line 4 "decomp/ST.exe/functions/006E5690/decomp.c"
void __thiscall st::fn_006E5690(void *this,undefined4 param_1,undefined4 param_2)

{
  /* ST_CALLSITE[006E56A3]: CALL dword ptr [EAX + 0x8]; [STIndirectCallsiteApplier] exact slot 0x8; mode=structural-presentation; signature=__thiscall;/undefined4;pointer:/void;/undefined4;/undefined4;/undefined4;/undefined4;/undefined4;/undefined4 */
  /* ST_PSEUDO[raw_indirect_call]: expected typed vtable or function-table callback call with the machine-proven calling convention */
  (**(code **)(*(int *)this + 8))(param_1,0,0,0,param_2);
  return;
}

// 006E5740 FUN_006e5740
#line 4 "decomp/ST.exe/functions/006E5740/decomp.c"
void __fastcall st::fn_006E5740(AnonShape_006E5740_EEA77B11 *param_1)

{
  int iVar1;
  uint *puVar2;
  int iVar3;
  byte local_24 [16];
  uint local_14;
  iVar3 = param_1->field_0010;
  if (iVar3 != 0) {
    iVar1 = STField<int>(iVar3,0xC);
    while (iVar1 != 0) {
      local_14 = 3;
      if (STField<int>(iVar3,0xC) == 0) {
        iVar3 = 0;
      }
      else {
        iVar3 = STField<int>(iVar3,0x1C);
      }
      puVar2 = *(undefined4 **)(iVar3 + 4);
      /* ST_CALLSITE[006E5778]: CALL dword ptr [EAX]; [STIndirectCallsiteApplier] exact slot 0x0; mode=structural-presentation; signature=__thiscall;/void;pointer:/void;/undefined4 */
      STStructuralVirtualCall<void>(puVar2, 0x0, local_24);
      st::fn_006E3970(param_1->field_0018,puVar2[2]);
      st::fn_006B0C70((DArrayTy *)param_1->field_0010,0);
      iVar3 = param_1->field_0010;
      iVar1 = STField<int>(iVar3,0xC);
    }
    param_1->field_000C = 0;
  }
  return;
}

// 006E5FB0 sub_006E5FB0
#line 4 "decomp/ST.exe/functions/006E5FB0/decomp.c"
/* [STReturnSemanticsApplier] machine_eax_return.
   Evidence: every reachable RET has a full-width EAX definition established inside the callee; at
   least two direct callers consume it and no caller-use path is unresolved; machine CFG audit:
   used=34, ignored=11, unknown=0

   [STReturnSemanticsApplier] returned_pointer_parameter.
   Evidence: every reachable RET receives full EAX from the same incoming pointer parameter this
   (ordinal=0); no intervening full or partial accumulator definition changes that value; machine
   CFG audit: used=34, ignored=11, unknown=0

   [STReturnSemanticsApplier] typed_pointer_return.
   Evidence: the script-owned anonymous constructor shell lost its unique exact allocation-extent
   proof; retain only the machine-proven pointer return */

void * __thiscall st::fn_006E5FB0(void *this)

{
  *(VTable_0079E1AC **)this = &st_global_0079E1AC;
  STField<undefined4>(this,4) = 0;
  STField<undefined4>(this,8) = 0;
  STField<undefined4>(this,0xc) = 0;
  STField<undefined4>(this,0x10) = 0;
  STField<undefined4>(this,0x14) = 1;
  return this;
}

// 006E5FD0 FUN_006e5fd0
#line 4 "decomp/ST.exe/functions/006E5FD0/decomp.c"
/* [STMessageHandlerApplier] Recovered common GetMessage envelope/signature.
   Evidence: family_entries=;
   family_names=AiBossClassTy::GetMessage|AiFltClassTy::GetMessage|AiPlrClassTy::GetMessage|AiTactClassTy::GetMessage|CPanelTy::GetMessage|ComboTy::GetMessage|ControlClassTy::GetMessage|CursorClassTy::GetMessage|DumpClassC::GetMessage|HelpStringTy::GetMessage|InputClassTy::GetMessage|MAdvTy::GetMessage|MMObjTy::GetMessage|MReportTy::GetMessage|MTaskTy::GetMessage|MTestTy::GetMessage|MoneyTy::GetMessage|OpticClassC::GetMessage|PanelTy::GetMessage|PopUpTy::GetMessage|RadioClassTy::GetMessage|STAlgaC::GetMessage|STAllPlayersC::GetMessage|STGameObjC::GetMessage|STGroupC::GetMessage|SliderClassTy::GetMessage|SoundManagerTy::GetMessage|TabClassTy::GetMessage|TraksClassTy::GetMessage|VisibleClassTy::GetMessage;
   ret4=1; direct_offsets={10:0,14:0,18:0,1c:0}; shared_zero_stub=true */

int __thiscall st::fn_006E5FD0(void *this,STMessage *message)

{
  return 0;
}

// 006E5FE0 FUN_006e5fe0
#line 4 "decomp/ST.exe/functions/006E5FE0/decomp.c"
/* [STPrototypeApplier] Propagated return.
   Evidence: 006E5FE0 returns return of FUN_006e3db0 @ 006E5FFC */

int __thiscall st::fn_006E5FE0(void *this,undefined4 *param_1)

{
  int iVar1;

  *param_1 = STField<undefined4>(this,8);
  param_1[1] = 2;

  iVar1 = st::fn_006E3DB0(STField<AppClassTy *>(this,0x10),
                       reinterpret_cast<RecoveredRecord_006E3DB0_0F66DDCF *>(param_1));
  return iVar1;
}

// 006E6000 FUN_006e6000
#line 4 "decomp/ST.exe/functions/006E6000/decomp.c"
/* [STPrototypeApplier] Propagated return.
   Evidence: 006E6000 returns return of FUN_006e5fe0 @ 006E6019 */

int __thiscall st::fn_006E6000(void *this,undefined4 param_1,undefined4 param_2,undefined4 *param_3)

{
  int iVar1;

  param_3[2] = param_2;
  param_3[3] = param_1;
  iVar1 = st::fn_006E5FE0(this,param_3);
  return iVar1;
}

// 006E6020 FUN_006e6020
#line 4 "decomp/ST.exe/functions/006E6020/decomp.c"
/* [STPrototypeApplier] Propagated return.
   Evidence: 006E6020 returns return of AppClassTy::PostMessage @ 006E603C */

int __thiscall st::fn_006E6020(void *this,undefined4 *param_1)

{
  int iVar1;

  *param_1 = STField<undefined4>(this,8);
  param_1[1] = 2;
  iVar1 = st::fn_006E3AB0(STField<AppClassTy *>(this,0x10),param_1);
  return iVar1;
}

// 006E6040 FUN_006e6040
#line 4 "decomp/ST.exe/functions/006E6040/decomp.c"
/* [STPrototypeApplier] Propagated return.
   Evidence: 006E6040 returns return of AppClassTy::PostNextMessage @ 006E605C */

int __thiscall st::fn_006E6040(void *this,undefined4 *param_1)

{
  int iVar1;

  *param_1 = STField<undefined4>(this,8);
  param_1[1] = 2;
  iVar1 = st::fn_006E3B50(STField<AppClassTy *>(this,0x10),param_1);
  return iVar1;
}

// 006E6060 FUN_006e6060
#line 4 "decomp/ST.exe/functions/006E6060/decomp.c"
void __thiscall st::fn_006E6060(void *this,undefined4 *param_1)

{
  *param_1 = STField<undefined4>(this,8);
  param_1[1] = 2;
  /* ST_CALLSITE[006E6078]: CALL dword ptr [EDX + 0x18]; [STIndirectCallsiteApplier] exact slot 0x18; mode=structural-presentation; signature=__thiscall;/undefined4;pointer:/void;/undefined4;/undefined4 */
  /* ST_PSEUDO[raw_indirect_call]: expected typed vtable or function-table callback call with the machine-proven calling convention */
  (**(code **)(*STField<int *>(this,0xc) + 0x18))(param_1);
  return;
}

// 006E6080 FUN_006e6080
#line 4 "decomp/ST.exe/functions/006E6080/decomp.c"
void __thiscall st::fn_006E6080(void *this,undefined4 param_1,undefined4 param_2,undefined4 *param_3)

{
  param_3[2] = param_2;
  param_3[3] = param_1;
  st::fn_006E6060(this,param_3);
  return;
}

// 006E60A0 sub_006E60A0
#line 4 "decomp/ST.exe/functions/006E60A0/decomp.c"
/* [STPrototypeApplier] Propagated return.
   Evidence: 006E60A0 returns return of SystemClassTy::PostMessage @ 006E60BC */

int __thiscall st::fn_006E60A0(void *this,undefined4 *param_1)

{
  int iVar1;

  *param_1 = STField<undefined4>(this,8);
  param_1[1] = 2;
  iVar1 = st::fn_006E5810(STField<SystemClassTy *>(this,0xc),param_1);
  return iVar1;
}

// 006E60C0 FUN_006e60c0
#line 4 "decomp/ST.exe/functions/006E60C0/decomp.c"
/* [STPrototypeApplier] Propagated return.
   Evidence: 006E60C0 returns return of SystemClassTy::PostNextMessage @ 006E60DC */

int __thiscall st::fn_006E60C0(void *this,undefined4 *param_1)

{
  int iVar1;

  *param_1 = STField<undefined4>(this,8);
  param_1[1] = 2;
  iVar1 = st::fn_006E58B0(STField<SystemClassTy *>(this,0xc),param_1);
  return iVar1;
}

// 006E60E0 sub_006E60E0
#line 4 "decomp/ST.exe/functions/006E60E0/decomp.c"
/* [STPrototypeApplier] Propagated return.
   Evidence: 006E60E0 returns STGroupBoatC::sub_006E60E0 this @ 006E60F8 */

STGroupBoatC * __thiscall st::fn_006E60E0(void *this)

{
  st::fn_006E5FB0(this);
  *(VTable_0079E1B0 **)this = &st_global_0079E1B0;
  STField<undefined4>(this,0x18) = 0;
  return static_cast<STGroupBoatC *>(this);
}

// 006E6130 FUN_006e6130
#line 4 "decomp/ST.exe/functions/006E6130/decomp.c"
void __thiscall st::fn_006E6130(void *this,undefined4 param_1,undefined4 param_2)

{
  /* ST_CALLSITE[006E6141]: CALL dword ptr [EAX + 0xc]; [STIndirectCallsiteApplier] exact slot 0xC; mode=structural-presentation; signature=__thiscall;/undefined4;pointer:/void;/undefined4;/undefined4;/undefined4;/undefined4;/undefined4 */
  /* ST_PSEUDO[raw_indirect_call]: expected typed vtable or function-table callback call with the machine-proven calling convention */
  (**(code **)(*(int *)this + 0xc))(param_1,0,0,param_2);
  return;
}

// 006E6150 FUN_006e6150
#line 4 "decomp/ST.exe/functions/006E6150/decomp.c"
void __thiscall
st::fn_006E6150(void *this,undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  /* ST_CALLSITE[006E6167]: CALL dword ptr [EAX + 0x8]; [STIndirectCallsiteApplier] exact slot 0x8; mode=structural-presentation; signature=__thiscall;/undefined4;pointer:/void;/undefined4;/undefined4;/undefined4;/undefined4;/undefined4;/undefined4 */
  /* ST_PSEUDO[raw_indirect_call]: expected typed vtable or function-table callback call with the machine-proven calling convention */
  (**(code **)(*(int *)this + 8))(param_1,param_2,param_3,0,param_4);
  return;
}

// 006E6460 FUN_006e6460
#line 4 "decomp/ST.exe/functions/006E6460/decomp.c"
/* [STPrototypeApplier] Propagated parameter 5.
   Evidence: 0052AFE0 -> 006E6460 @ 0052B134; literal 0 at 0052B10F | 00580B60 -> 006E6460 @
   00580C22; literal 1 at 00580C0D

   [STPrototypeApplier] Propagated return.
   Evidence: 006E6460 returns used as parameter 0 of FUN_006e6540 @ 0052B1F4 */

RecoveredRecordView_006E6540_42B9D3AB * __thiscall
st::fn_006E6460(void *this,undefined4 param_1,int param_2,undefined2 param_3,undefined2 param_4,
            byte param_5,int param_6)

{
  RecoveredRecordView_006E6540_42B9D3AB *pRVar1;

  if (param_2 < 1) {
    return nullptr;
  }

  pRVar1 = static_cast<RecoveredRecordView_006E6540_42B9D3AB *>(st::fn_006AAC10(0x1c));
  if (pRVar1 == nullptr) {
    return nullptr;
  }
  *(undefined4 *)(pRVar1 + 1) = param_1;
  pRVar1->field_0xc = param_5;
  *(undefined2 *)&pRVar1->field_0xe = param_3;
  pRVar1->field_0xd = param_6 != 0;
  pRVar1->field_0017 = (byte)param_2;
  *(undefined2 *)&pRVar1->field_0x10 = param_4;
  *(undefined2 *)&pRVar1->field_0x12 = 0x7fff;
  *(undefined2 *)&pRVar1->field_0x14 = 0x7fff;
  if (param_6 != 0) {
    st::fn_006B9910((undefined4 *)((int)this + 0x446),(int)pRVar1);
    return pRVar1;
  }
  st::fn_006B9910((undefined4 *)((int)this + 0x44a),(int)pRVar1);
  return pRVar1;
}

// 006E6540 FUN_006e6540
#line 4 "decomp/ST.exe/functions/006E6540/decomp.c"
/* [STReturnSemanticsApplier] ignored_eax_void.
   Evidence: all observed direct callers ignore the return register (ignored=3, used=0), and
   decompilation contains no value return
   [STAbiConsistencyApplier] machine_parameter_pointer_role target=parameter:0: parameter=/void *32
   Evidence: generic machine-word parameter reaches only unscaled address bases: direct_reads=1,
   pointer_dereferences=5, scalar_uses=0; sites=006E654C dereference: MOV dword ptr [ECX + 0x8],EAX
   | 006E6552 dereference: FSTP float ptr [ECX + 0x4] | 006E6561 dereference: MOV AL,byte ptr [ECX +
   0x16] | 006E6568 dereference: MOV DL,byte ptr [ECX + 0x17] | 006E6576 dereference: MOV byte ptr
   [ECX + 0x16],AL */

void __stdcall st::fn_006E6540(RecoveredRecordView_006E6540_42B9D3AB *param_1,undefined4 param_2,
                 undefined4 param_3,int param_4)

{
  param_1->field_0008 = param_3;
  param_1->field_0004 = param_2;
  if (param_4 != -2) {
    if (param_4 == -1) {
      param_4 = (byte)param_1->field_0016 + 1;
    }
    if ((int)(uint)param_1->field_0017 <= param_4) {
      param_4 = param_4 % (int)(uint)param_1->field_0017;
    }
    param_1->field_0016 = (char)param_4;
  }
  return;
}

// 006E6620 FUN_006e6620
#line 4 "decomp/ST.exe/functions/006E6620/decomp.c"
void __fastcall st::fn_006E6620(int param_1)

{
  st::fn_006B9890((int *)(param_1 + 0x442));
  return;
}

// 006E66F0 FUN_006e66f0
#line 4 "decomp/ST.exe/functions/006E66F0/decomp.c"
void __thiscall st::fn_006E66F0(void *this,int param_1)

{
  if (param_1 < STField<int>(this,0x41c)) {
    *(undefined1 *)(STField<int>(this,0x420) + param_1 * 4) = 0;
  }
  return;
}

// 006E67C0 FUN_006e67c0
#line 4 "decomp/ST.exe/functions/006E67C0/decomp.c"
void __thiscall
st::fn_006E67C0(void *this,undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
            undefined4 param_5,int param_6)

{
  uint *puVar1;
  puVar1 = STField<undefined4 *>(this,0x452);
  do {
    if (puVar1 == nullptr) {
LAB_006e67ea:
      puVar1 = static_cast<uint *>(st::fn_006AAC10(0x1c));
      if (puVar1 != nullptr) {
        st::fn_006B9910((undefined4 *)((int)this + 0x452),(int)puVar1);
LAB_006e67fe:
        puVar1[2] = param_1;
        puVar1[3] = param_2;
        puVar1[1] = param_6;
        puVar1[4] = param_3;
        puVar1[5] = param_4;
        puVar1[6] = param_5;
      }
      return;
    }
    if (puVar1[1] == param_6) {
      if (puVar1 != nullptr) goto LAB_006e67fe;
      goto LAB_006e67ea;
    }
    puVar1 = (undefined4 *)*puVar1;
  } while( true );
}

// 006E6830 FUN_006e6830
#line 4 "decomp/ST.exe/functions/006E6830/decomp.c"
void __thiscall st::fn_006E6830(void *this,int param_1)

{
  int *piVar1;

  piVar1 = STField<int *>(this,0x452);
  if (piVar1 != nullptr) {
    while (piVar1[1] != param_1) {
      piVar1 = (int *)*piVar1;
      if (piVar1 == nullptr) {
        return;
      }
    }
    if (piVar1 != nullptr) {
      st::fn_006B98C0((int *)((int)this + 0x452),piVar1);
      st::fn_006A5E90(reinterpret_cast<short *>(piVar1));
    }
  }
  return;
}

// 006E6870 FUN_006e6870
#line 4 "decomp/ST.exe/functions/006E6870/decomp.c"
byte __thiscall st::fn_006E6870(void *this,int param_1,int param_2)

{
  byte *pbVar1;
  byte bVar2;
  byte bVar3;

  bVar3 = 0;
  if (param_1 < STField<int>(this,0x41c)) {
    bVar2 = *(byte *)(STField<int>(this,0x420) + 3 + param_1 * 4);
    pbVar1 = (byte *)(STField<int>(this,0x420) + 3 + param_1 * 4);
    bVar3 = bVar2 & 1;
    if (param_2 != 0) {
      *pbVar1 = bVar2 | 1;
      return bVar3;
    }
    *pbVar1 = bVar2 & 0xfe;
  }
  return bVar3;
}

// 006E83F0 FUN_006e83f0
#line 4 "decomp/ST.exe/functions/006E83F0/decomp.c"
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* [STTypeFamilyApplier] EXACT_ANONYMOUS_LAYOUT.
   Evidence: exact anonymous structure fingerprint shared across functions

   [STTypeFamilyApplier] SOURCE_FUNCTION_FAMILY.
   Evidence: one script-owned pointer shape is anchored by one library source basename, multiple
   semantic function names, and exact first-argument call flow */

void __cdecl
st::fn_006E83F0(RecoveredSourceFamily_dibcopy *param_1,int param_2,int param_3,int param_4,int param_5)

{
  int iVar1;

  DAT_00856d8c = (uint)param_1->field_000E * param_1->field_0004 + 0x1f >> 3 & 0x1ffffffc;

  iVar1 = st::fn_006B4FA0(reinterpret_cast<RecoveredRecord_006B4FA0_DAC3A217 *>(param_1));
  DAT_00856da0 = param_4;
  _DAT_00856d80 = _DAT_0079dfd0 / (float)param_5;
  DAT_00856d88 = ((param_1->field_0008 - param_3) + -1) * DAT_00856d8c + param_2 + iVar1;
  DAT_00856d84 = param_4 / 2;
  return;
}

// 006E8460 FUN_006e8460
#line 4 "decomp/ST.exe/functions/006E8460/decomp.c"
/* [STPrototypeApplier] Propagated parameter 3.
   Evidence: raw retained-width parameter lifetime: width=1, reads=1, sites=006E8541 MOV AL,byte ptr
   [EBP + 0x14] */

void __cdecl st::fn_006E8460(int param_1,int param_2,uint param_3,byte param_4)

{
  int param_2_after_write;

  int iVar1;
  uint uVar2;
  int iVar3;
  int iVar4;
  byte *pbVar5;
  longlong lVar6;

  iVar1 = DAT_00856d84;
  lVar6 = st::fn_0072E288();
  auto param_1_after_write = (int)lVar6; /* compiler stack-slot lifetime split */
  lVar6 = st::fn_0072E288();
  iVar4 = (int)lVar6;
  if ((int)lVar6 < st::storage_bit_cast<int>(static_cast<uint32_t>(param_3 - 1))) {
    iVar4 = param_3 - 1;
  }
  if (st::storage_bit_cast<int>(static_cast<uint32_t>(DAT_00856da0 - param_3)) <= iVar4) {
    iVar4 = (DAT_00856da0 - param_3) + -1;
  }
  if (iVar1 < iVar4) {
    iVar3 = (iVar1 - DAT_00856da0) + iVar4;
    if (param_1_after_write <= iVar3 + 1) {
      param_1_after_write = iVar3 + 2;
    }
    if ((DAT_00856da0 - iVar4) + iVar1 <= (int)(param_1_after_write + param_3)) {
      param_1_after_write = ((DAT_00856da0 - iVar4) - param_3) + -1 + iVar1;
    }
  }
  else {
    if (param_1_after_write < iVar1 - iVar4) {
      param_1_after_write = iVar1 - iVar4;
    }
    if (iVar1 + iVar4 <= (int)(param_1_after_write + -1 + param_3)) {
      param_1_after_write = (iVar1 - param_3) + iVar4;
    }
  }
  param_2_after_write = 0; /* compiler stack-slot lifetime split */
  if (0 < (int)param_3) {
    do {
      pbVar5 = (byte *)((DAT_00856d88 - (param_2_after_write + iVar4) * DAT_00856d8c) + param_1_after_write);
      for (uVar2 = param_3 >> 2; uVar2 != 0; uVar2 = uVar2 - 1) {
        *(uint *)pbVar5 = CONCAT22(CONCAT11(param_4,param_4),CONCAT11(param_4,param_4));
        pbVar5 = pbVar5 + 4;
      }
      for (uVar2 = param_3 & 3; uVar2 != 0; uVar2 = uVar2 - 1) {
        *pbVar5 = param_4;
        pbVar5 = pbVar5 + 1;
      }
      param_2_after_write = param_2_after_write + 1;
    } while (param_2_after_write < (int)param_3);
  }
  return;
}

// 006E8840 FUN_006e8840
#line 1 "decomp/ST.exe/functions/006E8840/decomp.c"

/* [STReturnSemanticsApplier] ignored_eax_void.
   Evidence: all observed direct callers ignore the return register (ignored=3, used=0, unknown=0),
   and decompilation contains no value return */

void __stdcall st::fn_006E8840(AnonShape_006E8840_CF3FA5BA *param_1)

{
  int iVar1;
  int *piVar2;
  int *piVar3;
  int iVar4;
  int iVar5;
  int iVar6;
  int local_c;

  piVar2 = param_1->field_00A0;
  if (piVar2 != nullptr) {
    local_c = param_1->field_0094;
    iVar5 = 0;
    iVar6 = 0;
    if (0 < local_c) {
      do {
        piVar3 = (int *)piVar2[1];
        if ((piVar3 != nullptr) && (iVar4 = *piVar2, 0 < iVar4)) {
          do {
            iVar1 = *(int *)(*piVar3 + 4);
            if (iVar5 < iVar1) {
              iVar5 = iVar1;
            }
            iVar1 = *(int *)(*piVar3 + 8);
            if (iVar6 < iVar1) {
              iVar6 = iVar1;
            }
            piVar3 = piVar3 + 1;
            iVar4 = iVar4 + -1;
          } while (iVar4 != 0);
        }
        piVar2 = piVar2 + 2;
        local_c = local_c + -1;
      } while (local_c != 0);
    }
    param_1->field_0038 = iVar6;
    param_1->field_0034 = iVar5;
  }
  return;
}

// 006E89B0 FUN_006e89b0
#line 4 "decomp/ST.exe/functions/006E89B0/decomp.c"
int __thiscall
st::fn_006E89B0(void *this,int *param_1,undefined4 param_2,int param_3,undefined4 param_4,
            undefined1 param_5,undefined4 param_6,undefined4 param_7,undefined4 param_8,int param_9,
            undefined4 param_10,undefined4 param_11)

{
  int iVar1;
  int iVar1_mg0;
  uint *puVar2;
  iVar1_mg0 = st::fn_006E8660(static_cast<ST3DSMAPContext *>(this),param_1,0,0,0,0,0,0,0);
  if (iVar1_mg0 == 0) {
    iVar1 = STField<int>(this,0x31c) + *param_1 * 0x114;
    puVar2 = static_cast<uint *>(st::fn_006AAC70(param_3 * 0x10 + 0x25));
    *(undefined4 **)(iVar1 + 0xa0) = puVar2;
    if (puVar2 == nullptr) {
      return -2;
    }
    *puVar2 = param_2;
    *(int *)(STField<int>(iVar1,0xA0) + 4) = param_3;
    *(undefined4 *)(STField<int>(iVar1,0xA0) + 8) = param_6;
    *(undefined4 *)(STField<int>(iVar1,0xA0) + 0xc) = param_7;
    *(undefined4 *)(STField<int>(iVar1,0xA0) + 0x10) = param_8;
    *(undefined4 *)(STField<int>(iVar1,0xA0) + 0x14) = param_4;
    *(undefined1 *)(STField<int>(iVar1,0xA0) + 0x18) = param_5;
    *(int *)(STField<int>(iVar1,0xA0) + 0x19) = 0x168 - param_9;
    *(undefined4 *)(STField<int>(iVar1,0xA0) + 0x1d) = param_10;
    *(undefined4 *)(STField<int>(iVar1,0xA0) + 0x21) = param_11;
    STField<uint>(iVar1,0x4) = STField<uint>(iVar1,0x4) | 0x2005;
    iVar1_mg0 = 0;
  }
  return iVar1_mg0;
}

// 006E8AA0 FUN_006e8aa0
#line 4 "decomp/ST.exe/functions/006E8AA0/decomp.c"
int __thiscall st::fn_006E8AA0(void *this,uint *param_1,uint param_2)

{
  int iVar1;
  int iVar1_mg0;

  iVar1_mg0 = st::fn_006E8660(static_cast<ST3DSMAPContext *>(this),reinterpret_cast<int *>(param_1),0,0,0,0,0,0,0);
  if (iVar1_mg0 == 0) {
    iVar1 = STField<int>(this,0x31c) + *param_1 * 0x114;
    STField<uint>(iVar1,0x4) = STField<uint>(iVar1,0x4) | 0x1004;
    st::fn_006E8B00(this,*param_1,param_2);
    iVar1_mg0 = 0;
  }
  return iVar1_mg0;
}

// 006E8C50 FUN_006e8c50
#line 4 "decomp/ST.exe/functions/006E8C50/decomp.c"
/* [STAbiConsistencyApplier] machine_diagnostic_stack_prototype target=function:-1: prototype=void
   __stdcall FUN_006e8c50(char * diagnosticName) previous_return_type=/undefined Evidence: exact RET
   4 diagnostic wrapper reads EBP+8 before overlap, forwards that complete word through one register
   PUSH to a library reporter with an immutable %s format, tests the reporter result, and contains
   INT3; the reporter's residual EAX is not a source return; read_sites=006E8C53 MOV EAX,dword ptr
   [EBP + 0x8]; ret_sites=006E8C73 RET 0x4 */

void __stdcall st::fn_006E8C50(char *diagnosticName)

{
  int iVar2;

  iVar2 = st::fn_00730FA0(0,0,0,0,st::pointer_boundary_cast<byte *>("%s: error parameter \"spr_num\"\n"));
  if (iVar2 == 1) {
    STDebugBreak(); /* noreturn in standalone pseudocode */
  }
  return;
}

// 006E9080 FUN_006e9080
#line 4 "decomp/ST.exe/functions/006E9080/decomp.c"
undefined4 * __thiscall st::fn_006E9080(void *this,uint param_1,uint param_2,uint param_3)

{
  uint *puVar1;
  uint uVar2;
  int iVar3;
  ushort *puVar4;
  uint uVar5;
  if ((STField<uint>(this,0x310) <= param_1) ||
     (puVar1 = (uint *)(STField<int>(this,0x31c) + param_1 * 0x114), (*puVar1 & 0x8000) == 0)) {
    if (param_1 != 0xffffffff) {
      st::fn_006E8C50(st::mutable_c_string("AddStaticLandSpr"));
    }
    return nullptr;
  }
  uVar2 = puVar1[0x28];
  if ((((uVar2 != 0) && (param_2 < puVar1[0x25])) &&
      (iVar3 = **(int **)(uVar2 + 4 + param_2 * 8), iVar3 != 0)) &&
     (((int)param_3 < 0 || (param_3 < puVar1[0x25])))) {
    if ((int)param_3 < 0) {
      uVar5 = 0;
    }
    else {
      uVar5 = **(undefined4 **)(uVar2 + 4 + param_3 * 8);
    }
    puVar4 = st::fn_006E9000
                       (static_cast<ST3DSMAPContext *>(this),iVar3,(ushort)puVar1[0x21],(ushort)puVar1[0x22],puVar1[0x1d],
                        puVar1[0x1e],puVar1[0x1f],uVar5);
    st::fn_006E8BA0(this,param_1);
    return (undefined4 *)puVar4;
  }
  st::fn_006E91A0(st::mutable_c_string("AddStaticLandSpr"));
  st::fn_006E8BA0(this,param_1);
  return nullptr;
}

// 006E91A0 FUN_006e91a0
#line 4 "decomp/ST.exe/functions/006E91A0/decomp.c"
/* [STAbiConsistencyApplier] machine_diagnostic_stack_prototype target=function:-1: prototype=void
   __stdcall FUN_006e91a0(char * diagnosticName) previous_return_type=/undefined Evidence: exact RET
   4 diagnostic wrapper reads EBP+8 before overlap, forwards that complete word through one register
   PUSH to a library reporter with an immutable %s format, tests the reporter result, and contains
   INT3; the reporter's residual EAX is not a source return; read_sites=006E91A3 MOV EAX,dword ptr
   [EBP + 0x8]; ret_sites=006E91C3 RET 0x4 */

void __stdcall st::fn_006E91A0(char *diagnosticName)

{
  int iVar2;

  iVar2 = st::fn_00730FA0(0,0,0,0,st::pointer_boundary_cast<byte *>("%s: error parameter \"plane_num\"\n"));
  if (iVar2 == 1) {
    STDebugBreak(); /* noreturn in standalone pseudocode */
  }
  return;
}

// 006E93C0 FUN_006e93c0
#line 4 "decomp/ST.exe/functions/006E93C0/decomp.c"
void __thiscall st::fn_006E93C0(void *this,uint param_1,int param_2,uint param_3)

{
  uint *puVar1;
  ushort *puVar2;
  byte *pbVar3;
  uint uVar4;
  int iVar5;
  int iVar6;

  if ((STField<uint>(this,0x310) <= param_1) ||
     (puVar1 = (uint *)(STField<int>(this,0x31c) + param_1 * 0x114), (*puVar1 & 0x8000) == 0)) {
    if (param_1 != 0xffffffff) {
      st::fn_006E8C50(st::mutable_c_string("SprPlaneSetClipPlane"));
    }
    return;
  }
  if (param_2 < (int)puVar1[0x25]) {
    if ((int)param_3 < 0) {
      puVar2 = (ushort *)(puVar1[0x29] + 2 + param_2 * 4);
      *puVar2 = *puVar2 & 0xdfff;
      uVar4 = puVar1[0x25];
      iVar5 = 0;
      if (0 < (int)uVar4) {
        iVar6 = puVar1[0x29] + 2;
        do {
          if ((STField<byte>(iVar6,0x1) & 0x20) != 0) break;
          iVar5 = iVar5 + 1;
          iVar6 = iVar6 + 4;
        } while (iVar5 < (int)uVar4);
      }
      if (iVar5 < (int)uVar4) {
        return;
      }
      puVar1[0x23] = 0xffffffff;
      return;
    }
    if ((int)param_3 < (int)puVar1[0x25]) {
      pbVar3 = (byte *)(puVar1[0x29] + 3 + param_2 * 4);
      *pbVar3 = *pbVar3 | 0x20;
      puVar1[0x23] = param_3;
      return;
    }
  }
  st::fn_006E91A0(st::mutable_c_string("SprPlaneSetClipPlane"));
  return;
}

// 006E9490 FUN_006e9490
#line 4 "decomp/ST.exe/functions/006E9490/decomp.c"
/* [STReturnSemanticsApplier] diagnostic_residue_void.
   Evidence: every direct caller kills EAX before reading it and at least one callee return path
   consists of a machine-proven void diagnostic wrapper followed only by an epilogue; machine CFG
   audit: used=0, ignored=2, unknown=0 */

void __thiscall st::fn_006E9490(void *this,uint *param_1,int param_2,int param_3)

{
  uint *puVar1;
  ushort *puVar2;
  byte *pbVar3;

  if ((STField<uint *>(this,0x310) <= param_1) ||
     (puVar1 = (uint *)(STField<int>(this,0x31c) + (int)param_1 * 0x114), (*puVar1 & 0x8000) == 0
     )) {
    if (st::machine_word_boundary_cast<uint>(param_1) != st::machine_word_boundary_cast<uint>((uint *)0xffffffff)) {
      st::fn_006E8C50(st::mutable_c_string("SprSetPlaneMask"));
    }
    return;
  }
  if ((int)puVar1[0x25] <= param_2) {
    st::fn_006E91A0(st::mutable_c_string("SprSetPlaneMask"));
    return;
  }
  if (param_3 != 0) {
    puVar2 = (ushort *)(puVar1[0x29] + 2 + param_2 * 4);
    *puVar2 = *puVar2 & 0xfff7;
    return;
  }
  pbVar3 = (byte *)(puVar1[0x29] + 2 + param_2 * 4);
  *pbVar3 = *pbVar3 | 8;
  return;
}

// 006E9A10 FUN_006e9a10
#line 4 "decomp/ST.exe/functions/006E9A10/decomp.c"
/* [STReturnSemanticsApplier] ignored_eax_void.
   Evidence: all observed direct callers ignore the return register (ignored=6, used=0, unknown=0),
   and decompilation contains no value return */

void __stdcall st::fn_006E9A10(uint *param_1,int param_2,uint param_3)

{
  ushort uVar1;
  uint uVar2;
  int iVar3;
  uint uVar4;

  uVar2 = param_1[0x28];
  if ((uVar2 != 0) && (*(int *)(uVar2 + 4 + param_2 * 8) != 0)) {
    if ((int)param_3 < 0) {
      uVar4 = (uint)*(short *)(param_1[0x29] + param_2 * 4);
      if (param_3 == 0xffffffff) {
        uVar4 = uVar4 + 1;
      }
      iVar3 = *(int *)(uVar2 + param_2 * 8);
      param_3 = uVar4 & 0xffff;
      if ((iVar3 != 0) && (iVar3 <= (int)param_3)) {
        param_3 = 0;
      }
    }
    else {
      iVar3 = *(int *)(uVar2 + param_2 * 8);
      if (0 < iVar3) {
        param_3 = (int)param_3 % iVar3;
      }
    }
    if ((((param_1[2] == 0) && ((*param_1 & 0x10000) != 0)) &&
        (iVar3 = param_1[0x29] + param_2 * 4,
        (int)*(short *)(param_1[0x29] + param_2 * 4) != param_3)) &&
       (uVar1 = STField<ushort>(iVar3,0x2), (uVar1 & 0xc000) == 0xc000)) {
      STField<ushort>(iVar3,0x2) = uVar1 | 0x80;
      if ((*(byte *)(param_1[0x29] + 2 + param_2 * 4) & 0x40) != 0) {
        *param_1 = *param_1 | 0x800;
        *(short *)(param_1[0x29] + param_2 * 4) = (short)param_3;
        return;
      }
      *param_1 = *param_1 & 0xff87ffff | 0x4c;
    }
    *(short *)(param_1[0x29] + param_2 * 4) = (short)param_3;
  }
  return;
}

// 006E9DD0 FUN_006e9dd0
#line 4 "decomp/ST.exe/functions/006E9DD0/decomp.c"
/* [STReturnSemanticsApplier] diagnostic_residue_void.
   Evidence: every direct caller kills EAX before reading it and at least one callee return path
   consists of a machine-proven void diagnostic wrapper followed only by an epilogue; machine CFG
   audit: used=0, ignored=1, unknown=0 */

void __thiscall st::fn_006E9DD0(void *this,uint *param_1,uint param_2)

{
  uint *puVar1;
  byte *pbVar2;

  if ((param_1 < STField<uint *>(this,0x310)) &&
     (puVar1 = (uint *)(STField<int>(this,0x31c) + (int)param_1 * 0x114), (*puVar1 & 0x8000) != 0
     )) {
    if (puVar1[0x28] != 0) {
      if (puVar1[0x25] <= param_2) {
        st::fn_006E91A0(st::mutable_c_string("SprPlaneShow1"));
        return;
      }
      if (*(int *)(puVar1[0x28] + 4 + param_2 * 8) != 0) {
        pbVar2 = (byte *)(puVar1[0x29] + 3 + param_2 * 4);
        *pbVar2 = *pbVar2 | 0x80;
        return;
      }
    }
  }
  else if (st::machine_word_boundary_cast<uint>(param_1) != st::machine_word_boundary_cast<uint>((uint *)0xffffffff)) {
    st::fn_006E8C50(st::mutable_c_string("SprPlaneShow1"));
  }
  return;
}

// 006E9E60 FUN_006e9e60
#line 4 "decomp/ST.exe/functions/006E9E60/decomp.c"
/* [STReturnSemanticsApplier] diagnostic_residue_void.
   Evidence: every direct caller kills EAX before reading it and at least one callee return path
   consists of a machine-proven void diagnostic wrapper followed only by an epilogue; machine CFG
   audit: used=0, ignored=1, unknown=0 */

void __thiscall st::fn_006E9E60(void *this,uint *param_1,uint param_2)

{
  uint *puVar1;
  ushort *puVar2;

  if ((param_1 < STField<uint *>(this,0x310)) &&
     (puVar1 = (uint *)(STField<int>(this,0x31c) + (int)param_1 * 0x114), (*puVar1 & 0x8000) != 0
     )) {
    if (puVar1[0x28] != 0) {
      if (puVar1[0x25] <= param_2) {
        st::fn_006E91A0(st::mutable_c_string("SprPlaneHide1"));
        return;
      }
      if (*(int *)(puVar1[0x28] + 4 + param_2 * 8) != 0) {
        puVar2 = (ushort *)(puVar1[0x29] + 2 + param_2 * 4);
        *puVar2 = *puVar2 & 0x7fff;
        return;
      }
    }
  }
  else if (st::machine_word_boundary_cast<uint>(param_1) != st::machine_word_boundary_cast<uint>((uint *)0xffffffff)) {
    st::fn_006E8C50(st::mutable_c_string("SprPlaneHide1"));
  }
  return;
}

// 006EA190 FUN_006ea190
#line 4 "decomp/ST.exe/functions/006EA190/decomp.c"
uint __thiscall st::fn_006EA190(void *this,uint param_1,uint param_2,int param_3)

{
  uint *puVar1;
  ushort *puVar2;
  ushort uVar3;
  uint uVar4;
  uint uVar5;
  int iVar6;
  byte *pbVar7;

  if ((param_1 < STField<uint>(this,0x310)) &&
     (puVar1 = (uint *)(STField<int>(this,0x31c) + param_1 * 0x114),
     (*(uint *)(STField<int>(this,0x31c) + param_1 * 0x114) & 0x8000) != 0)) {
    if (puVar1[0x25] <= param_2) {
      st::fn_006E91A0(st::mutable_c_string("SprSetPlaneNoRstBk"));
      return 0;
    }
    puVar2 = (ushort *)(puVar1[0x29] + 2 + param_2 * 4);
    uVar3 = *(ushort *)(puVar1[0x29] + 2 + param_2 * 4);
    uVar5 = (uVar3 & 0x40) >> 6;
    if (param_3 != 0) {
      *puVar2 = uVar3 | 0x40;
      *puVar1 = *puVar1 | 0x400;
      return uVar5;
    }
    *puVar2 = uVar3 & 0xffbf;
    uVar4 = puVar1[0x25];
    iVar6 = 0;
    if (0 < (int)uVar4) {
      pbVar7 = (byte *)(puVar1[0x29] + 2);
      do {
        if ((*pbVar7 & 0x40) != 0) break;
        iVar6 = iVar6 + 1;
        pbVar7 = pbVar7 + 4;
      } while (iVar6 < (int)uVar4);
    }
    if ((int)uVar4 <= iVar6) {
      *puVar1 = *puVar1 & 0xfffffbff;
      return uVar5;
    }
  }
  else {
    if (param_1 != 0xffffffff) {
      st::fn_006E8C50(st::mutable_c_string("SprSetPlaneNoRstBk"));
    }
    uVar5 = 0;
  }
  return uVar5;
}

// 006EA340 FUN_006ea340
#line 4 "decomp/ST.exe/functions/006EA340/decomp.c"
/* [STReturnSemanticsApplier] diagnostic_residue_void.
   Evidence: every direct caller kills EAX before reading it and at least one callee return path
   consists of a machine-proven void diagnostic wrapper followed only by an epilogue; machine CFG
   audit: used=0, ignored=16, unknown=0 */

void __thiscall st::fn_006EA340(void *this,uint param_1,int param_2,uint param_3)

{
  int iVar1;
  int iVar2;

  if (param_1 < STField<uint>(this,0x310)) {
    iVar2 = STField<int>(this,0x31c);
    iVar1 = iVar2 + param_1 * 0x114;
    if ((*(uint *)(iVar2 + param_1 * 0x114) & 0x8000) != 0) {
      if (((-1 < param_2) && (param_2 < (int)STField<uint>(this,0x310))) &&
         ((*(uint *)(iVar2 + param_2 * 0x114) & 0x8000) != 0)) {
        /* ST_PSEUDO[raw_pointer_offset]: candidate structure field after proof; otherwise retain buffer arithmetic */
        if (*(uint *)(iVar2 + param_2 * 0x114 + 0x94) <= param_3) {
          st::fn_006E91A0(st::mutable_c_string("SprSetLevPlane"));
          return;
        }
        STField<int>(iVar1,0x1C) = param_2;
        STField<uint>(iVar1,0x20) = param_3;
        STField<uint>(iVar1,0x4) = STField<uint>(iVar1,0x4) & 0xffffffcf | 0x40;
        return;
      }
      goto LAB_006ea3ca;
    }
  }
  if (param_1 == 0xffffffff) {
    return;
  }
LAB_006ea3ca:
  st::fn_006E8C50(st::mutable_c_string("SprSetLevPlane"));
  return;
}

// 006EAD40 FUN_006ead40
#line 4 "decomp/ST.exe/functions/006EAD40/decomp.c"
/* [STReturnSemanticsApplier] ignored_eax_void.
   Evidence: all observed direct callers ignore the return register (ignored=3, used=0), and
   decompilation contains no value return

   [STReturnSemanticsApplier] repair_unsafe_eax_rollback.
   Evidence: restore the earlier evidence-backed void type after an unsafe automated rollback;
   post-CALL EAX reads alone do not prove a source-level return value; machine CFG audit: used=1,
   ignored=4, unknown=0 */

void __thiscall
st::fn_006EAD40(void *this,undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
            undefined4 param_5,undefined4 param_6,undefined4 param_7)

{
  STField<undefined4>(this,0x334) = param_1;
  STField<undefined4>(this,0x338) = param_2;
  STField<undefined4>(this,0x33c) = param_3;
  STField<undefined4>(this,0x340) = param_4;
  STField<undefined4>(this,0x344) = param_5;
  STField<undefined4>(this,0x348) = param_6;
  STField<undefined4>(this,0x34c) = param_7;
  return;
}

// 006EB4B0 FUN_006eb4b0
#line 1 "decomp/ST.exe/functions/006EB4B0/decomp.c"

int __stdcall st::fn_006EB4B0(int param_1,int param_2)

{
  int iVar1;
  int iVar2;
  int iVar3;

  iVar1 = param_1;

  iVar2 = st::fn_006BB8B0((RecoveredRecordView_006BB8B0_05970482 *)param_1);
  if (iVar2 == 0) {
    param_1 = 0;
    while( true ) {

      /* ST_PSEUDO[raw_pointer_offset]: candidate structure field after proof; otherwise retain buffer arithmetic */
      iVar3 = st::fn_006BBE40(*(int **)(iVar1 + 0x44),(uint *)(param_2 + 0x4ea),
                           (int *)(param_2 + 0x4ee),0x20);
      if (iVar3 == 0) break;
      if (iVar3 != -0x7789fe3e) {
        if (iVar3 != 0) {
          st::fn_006BB980((AnonShape_006BB980_E41494A1 *)iVar1);
          return iVar3;
        }
        break;
      }
      st::fn_006CEC40((AnonShape_006CEC40_BB23E716 *)iVar1);
      param_1 = param_1 + 1;
      if (1 < param_1) {
        st::fn_006BB980((AnonShape_006BB980_E41494A1 *)iVar1);
        return -0x7789fe3e;
      }
    }
    iVar2 = 0;
  }
  return iVar2;
}

// 006EB540 FUN_006eb540
#line 4 "decomp/ST.exe/functions/006EB540/decomp.c"
/* [STPrototypeApplier] Propagated return.
   Evidence: 006EB540 returns zeroed full register at 006EB561 @ 006EB565 */

uint __stdcall st::fn_006EB540(RecoveredRecord_006EB540_A3400F06 *param_1)

{
  /* ST_CALLSITE[006EB552]: CALL dword ptr [ECX + 0x80] */
  /* ST_PSEUDO[raw_indirect_call]: expected typed vtable or function-table callback call with the machine-proven calling convention */
  (**(code **)(param_1->entries_0004[0x11]->field_0000 + 0x80))(param_1->entries_0004[0x11],0);
  st::fn_006BB980(reinterpret_cast<AnonShape_006BB980_E41494A1 *>(param_1->entries_0004));
  return 0;
}

// 006EB570 FUN_006eb570
#line 4 "decomp/ST.exe/functions/006EB570/decomp.c"
undefined4 __stdcall st::fn_006EB570(int *param_1,AnonShape_006EB570_80B255F3 *param_2)

{
  alignas(4) byte st_stack_frame[192];

  int iVar1;
  uint uVar2;
  char *pcVar3;
  int iVar4;
  void *pvVar5;
  byte *pbVar6;
  int iVar7;
  int iVar8;
  int iVar9;
  int rowCount;
  int local_9c;
  int local_94;
  int local_90;
  uint local_8c;
  int local_84;
  int local_80;
  int local_7c;
  int local_74;
  int local_70;
  int local_6c;
  uint local_68;
  int local_64;
  byte *local_60;
  int local_5c;
  int local_58;
  byte *local_54;
  int local_50;
  int local_4c;
  int local_48;
  int local_44;
  uint local_40;
  int local_3c;
  char *local_38;
  int local_34;
  int local_30;
  uint local_2c;
  int local_28;
  int local_24;
  byte *local_1c;
  void *local_14;
  byte *puStack_10;
  undefined *puStack_c;
  uint local_8;
  puStack_c = (undefined *)&DAT_0079e1d8;
  puStack_10 = (byte *)&st_image_0072D964;
  local_14 = ExceptionList;
  local_1c = (st_stack_frame + 0);
  iVar1 = *(int *)param_2;
  iVar9 = *(int *)&param_2->field_0x4;
  local_8 = 0;
  if ((*(int *)&param_2->field_0x18 == 0) || (param_2->field_0466 == 0)) {
    /* ST_PSEUDO[stack_slot_reuse]: compiler reused a dead incoming argument slot; split the post-write lifetime into a local variable */
    if (param_1 == nullptr) {
      ExceptionList = &local_14;
      st::fn_006CEA60((byte *)param_2->field_04EA,param_2->field_04EE,*(byte **)(iVar9 + 0x474),
               STField<int>(iVar9,0x478),STField<uint>(iVar1,0xC),STField<int>(iVar1,0x10));
      ExceptionList = local_14;
      return 0;
    }
    iVar1 = STField<int>(iVar9,0x478);
    iVar8 = param_1[1];
    iVar7 = *param_1;
    rowCount = param_1[3];
    uVar2 = param_1[2];
    pbVar6 = (byte *)(iVar8 * iVar1 + STField<int>(iVar9,0x474) + iVar7);
    ExceptionList = &local_14;
    local_1c = (st_stack_frame + 0);
  }
  else {
    if (param_1 == nullptr) {
      local_34 = 0;
      local_30 = 0;
      local_2c = STField<uint>(iVar1,0xC);
      local_28 = STField<int>(iVar1,0x10);
      param_1 = &local_34;
    }
    else {
      local_34 = *param_1;
      local_30 = param_1[1];
      local_2c = param_1[2];
      local_28 = param_1[3];
    }
    ExceptionList = &local_14;
    local_1c = (st_stack_frame + 0);

    iVar1 = st::fn_006B0460(&local_70,&local_34,&param_2->field_048E);
    if (iVar1 != 0) {
      iVar7 = (local_70 - param_2->field_0476) - param_2->field_048E;
      iVar1 = param_2->field_04E2;
      local_84 = iVar7 - iVar1 * (iVar7 / iVar1);
      iVar8 = (local_6c - param_2->field_0492) - param_2->field_047A;
      local_9c = param_2->field_04E6;
      local_5c = iVar8 - local_9c * (iVar8 / local_9c);
      local_4c = iVar7 / iVar1 + param_2->field_047E;
      local_58 = st::storage_bit_cast<int>(static_cast<uint32_t>((local_68 - 1) + iVar7)) / iVar1 + param_2->field_047E;
      local_7c = iVar8 / local_9c + param_2->field_0482;
      local_90 = (local_64 + -1 + iVar8) / local_9c + param_2->field_0482;
      local_94 = param_2->field_04B2 * local_7c + *(int *)&param_2->field_0x18;
      if ((*(char *)(local_94 + local_4c) != -1) || (*(char *)(local_94 + local_58) != -1)) {
LAB_006eb7d3:
        pcVar3 = (char *)(param_2->field_04B2 * local_90 + *(int *)&param_2->field_0x18);
        if ((pcVar3[local_4c] == -1) && (pcVar3[local_58] == -1)) {
          local_3c = local_64 + local_6c;
          iVar1 = ((local_3c - (local_90 - param_2->field_0482) * param_2->field_04E6) -
                  param_2->field_0492) - param_2->field_047A;
          local_38 = pcVar3;
          for (local_48 = local_90; iVar7 = local_4c, local_7c < local_48; local_48 = local_48 + -1)
          {
            for (; local_44 = iVar7, iVar7 <= local_58; iVar7 = iVar7 + 1) {
              if (local_38[iVar7] != -1) {
                if (iVar7 <= local_58) goto LAB_006eb87f;
                break;
              }
            }
            local_3c = local_3c - iVar1;
            iVar1 = param_2->field_04E6;
            local_38 = st::pointer_boundary_cast<char *>(local_38 + -param_2->field_04B2);
          }
LAB_006eb87f:
          if (local_3c < local_64 + local_6c) {
            local_64 = local_3c - local_6c;
            local_90 = local_48;
          }
        }
        if ((*(char *)(local_94 + local_4c) == -1) && (pcVar3[local_4c] == -1)) {
          local_8c = param_2->field_04E2 - local_84;
          local_24 = local_70;
          for (local_44 = local_4c; local_44 <= local_58; local_44 = local_44 + 1) {
            local_48 = local_7c;
            for (local_38 = (char *)(local_44 + local_94);
                (local_48 <= local_90 && (*local_38 == -1));
                local_38 = st::pointer_boundary_cast<char *>(local_38 + param_2->field_04B2)) {
              local_48 = local_48 + 1;
            }
            if (local_48 <= local_90) break;
            local_24 = local_24 + local_8c;
            local_8c = param_2->field_04E2;
          }
          if (local_70 < local_24) {
            local_68 = local_68 + (local_70 - local_24);
            local_84 = 0;
            local_70 = local_24;
            local_4c = local_44;
          }
        }
        if ((*(char *)(local_94 + local_58) == -1) && (pcVar3[local_58] == -1)) {
          local_24 = local_68 + local_70;
          iVar1 = ((local_24 - (local_58 - param_2->field_047E) * param_2->field_04E2) -
                  param_2->field_048E) - param_2->field_0476;
          for (local_44 = local_58; local_4c < local_44; local_44 = local_44 + -1) {
            local_48 = local_7c;
            for (local_38 = (char *)(local_44 + local_94);
                (local_48 <= local_90 && (*local_38 == -1));
                local_38 = st::pointer_boundary_cast<char *>(local_38 + param_2->field_04B2)) {
              local_48 = local_48 + 1;
            }
            if (local_48 <= local_90) break;
            local_24 = local_24 - iVar1;
            iVar1 = param_2->field_04E2;
          }
          if (local_24 < st::storage_bit_cast<int>(static_cast<uint32_t>(local_68 + local_70))) {
            local_68 = local_24 - local_70;
            local_58 = local_44;
          }
        }
        if (local_30 < local_6c) {
          st::fn_006CEA60((byte *)(param_2->field_04EE * local_30 + param_2->field_04EA + local_34),
                   param_2->field_04EE,
                   (byte *)(STField<int>(iVar9,0x478) * local_30 + STField<int>(iVar9,0x474) + local_34)
                   ,STField<int>(iVar9,0x478),local_2c,local_6c - local_30);
        }
        iVar1 = ((local_28 - local_64) - local_6c) + local_30;
        if (0 < iVar1) {
          st::fn_006CEA60((byte *)((local_64 + local_6c) * param_2->field_04EE + param_2->field_04EA +
                           local_34),param_2->field_04EE,
                   (byte *)((local_64 + local_6c) * STField<int>(iVar9,0x478) +
                            STField<int>(iVar9,0x474) + local_34),STField<int>(iVar9,0x478),local_2c,
                   iVar1);
        }
        if (local_34 < local_70) {
          st::fn_006CEA60((byte *)(param_2->field_04EE * local_6c + param_2->field_04EA + local_34),
                   param_2->field_04EE,
                   (byte *)(STField<int>(iVar9,0x478) * local_6c + STField<int>(iVar9,0x474) + local_34)
                   ,STField<int>(iVar9,0x478),local_70 - local_34,local_64);
        }
        uVar2 = ((local_2c - local_68) - local_70) + local_34;
        if (0 < (int)uVar2) {
          st::fn_006CEA60((byte *)(param_2->field_04EE * local_6c + param_2->field_04EA + local_68 +
                           local_70),param_2->field_04EE,
                   (byte *)(STField<int>(iVar9,0x478) * local_6c + STField<int>(iVar9,0x474) + local_68
                           + local_70),STField<int>(iVar9,0x478),uVar2,local_64);
        }
        local_9c = param_2->field_04E6 - local_5c;
        local_3c = local_6c;
        local_38 = (char *)local_94;
        for (local_80 = local_7c; local_80 <= local_90; local_80 = local_80 + 1) {
          if (local_64 < local_9c) {
            local_9c = local_64;
          }
          local_50 = local_84;
          local_40 = local_68;
          local_74 = local_4c;
          local_24 = local_70;
          while( true ) {
            pbVar6 = (byte *)(param_2->field_04EE * local_3c + param_2->field_04EA + local_24);
            local_54 = (byte *)(STField<int>(iVar9,0x478) * local_3c + STField<int>(iVar9,0x474) +
                               local_24);
            local_8c = param_2->field_04E2 - local_50;
            uVar2 = (uint)*(byte *)(local_74 + local_94);
            if (((uVar2 == 0xff) || (uVar2 == 0x20)) || (uVar2 == 0)) {
              while ((local_74 < local_58 && (*(byte *)(local_74 + 1 + local_94) == uVar2))) {
                local_8c = local_8c + param_2->field_04E2;
                local_74 = local_74 + 1;
              }
              if ((int)local_40 < (int)local_8c) {
                local_8c = local_40;
              }
              if (uVar2 == 0xff) {
                st::fn_006CEA60(pbVar6,param_2->field_04EE,local_54,STField<int>(iVar9,0x478),local_8c,
                         local_9c);
              }
              else {
                if (uVar2 == 0x20) {
                  pvVar5 = (void *)(*(int *)&param_2->field_0x154 + 0x1000);
                }
                else {
                  pvVar5 = (void *)(*(int *)&param_2->field_0x154 + 0x1800);
                }
                st::fn_00750590(pbVar6,param_2->field_04EE,local_54,STField<int>(iVar9,0x478),local_8c,
                             local_9c,pvVar5);
              }
            }
            else {
              if ((int)local_40 < (int)local_8c) {
                local_8c = local_40;
              }
              local_60 = (undefined1 *)
                         (*(int *)(param_2->field_0472 + uVar2 * 4) + param_2->field_04E2 * local_5c
                         + local_50);
              st::fn_00750660(pbVar6,param_2->field_04EE,local_54,STField<int>(iVar9,0x478),local_60,
                           param_2->field_04E2,local_8c,local_9c,*(int *)&param_2->field_0x154);
            }
            local_74 = local_74 + 1;
            if (local_58 < local_74) break;
            local_50 = 0;
            local_24 = local_24 + local_8c;
            local_40 = local_40 - local_8c;
          }
          local_64 = local_64 - local_9c;
          local_3c = local_3c + local_9c;
          local_9c = param_2->field_04E6;
          local_94 = local_94 + param_2->field_04B2;
          local_5c = 0;
        }
        ExceptionList = local_14;
        return 0;
      }
      local_9c = local_9c - local_5c;
      local_3c = local_6c;
      for (local_48 = local_7c; iVar1 = local_4c, local_48 <= local_90; local_48 = local_48 + 1) {
        for (; local_44 = iVar1, iVar1 <= local_58; iVar1 = iVar1 + 1) {
          if (*(char *)(iVar1 + local_94) != -1) {
            if (iVar1 <= local_58) goto LAB_006eb763;
            break;
          }
        }
        local_3c = local_3c + local_9c;
        local_9c = param_2->field_04E6;
        local_94 = local_94 + param_2->field_04B2;
      }
LAB_006eb763:
      if (local_48 <= local_90) {
        if (local_6c < local_3c) {
          local_64 = local_64 + (local_6c - local_3c);
          local_7c = local_48;
          local_5c = 0;
          local_6c = local_3c;
        }
        goto LAB_006eb7d3;
      }
      iVar1 = STField<int>(iVar9,0x478);
      iVar4 = param_1[1];
      iVar7 = *param_1;
      iVar8 = param_2->field_04EE;
      rowCount = param_1[3];
      uVar2 = param_1[2];
      pbVar6 = (byte *)(iVar4 * iVar1 + STField<int>(iVar9,0x474) + iVar7);
      iVar9 = iVar8;
      goto LAB_006ebde1;
    }
    iVar1 = STField<int>(iVar9,0x478);
    iVar8 = param_1[1];
    iVar7 = *param_1;
    rowCount = param_1[3];
    uVar2 = param_1[2];
    pbVar6 = (byte *)(iVar8 * iVar1 + STField<int>(iVar9,0x474) + iVar7);
  }
  iVar4 = param_2->field_04EE;
  iVar9 = iVar4;
LAB_006ebde1:
  st::fn_006CEA60((byte *)(iVar8 * iVar4 + param_2->field_04EA + iVar7),iVar9,pbVar6,iVar1,uVar2,rowCount);
  ExceptionList = local_14;
  return 0;
}

// 006EF3E0 FUN_006ef3e0
#line 4 "decomp/ST.exe/functions/006EF3E0/decomp.c"
undefined1 * __cdecl st::fn_006EF3E0(LPCSTR param_1,undefined4 param_2)

{
  DAT_00856dc0 = 0;
  /* ST_CALLSITE[006EF3F7]: CALL dword ptr [0x0085bde8] */
  st::external_00000080(reinterpret_cast<LPSTR>(&DAT_00856dc0),reinterpret_cast<char *>(param_1),param_2);
  return (undefined1 *)&DAT_00856dc0;
}
