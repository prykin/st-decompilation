#include "st/generated.hpp"
// Generated translation unit: source/recovered/by_address/0057.cpp

// 00571240 FUN_00571240
#line 4 "decomp/ST.exe/functions/00571240/decomp.c"
/* [STPrototypeApplier] Propagated parameter 0.
   Evidence: 004EEA40 -> 00571240 @ 004EEB34 | 004EEA40 -> 00571240 @ 004EEBCA | 004F05C0 ->
   00571240 @ 004F068A | 004F05C0 -> 00571240 @ 004F0702 | 004F5690 -> 00571240 @ 004F5DF2 |
   004F5690 -> 00571240 @ 004F6195 | 00503450 -> 00571240 @ 00503908 | 005107C0 -> 00571240 @
   00510A5F | 00539280 -> 00571240 @ 00539388 | 005397F0 -> 00571240 @ 00539960 | 0053EF20 ->
   00571240 @ 0053F04A | 005400F0 -> 00571240 @ 0054026C | 005400F0 -> 00571240 @ 005402B3 */

LPSTR __cdecl st::fn_00571240(char *text,int param_2)

{
  char *pcVar1;
  LPSTR pCVar2;
  char *text_00;

  if (param_2 == 0) {
    if (DAT_0080874e == 2) {
      pcVar1 = &CHAR_B_007ca248;
    }
    else if (DAT_0080874e == 3) {
      pcVar1 = &CHAR_S_007ca24c;
    }
    else {
      pcVar1 = &CHAR_W_007ca250;
    }
    text_00 = st::mutable_c_string("%s_%s");
  }
  else {
    if (DAT_0080874e == 0) {
      pcVar1 = (char *)0x1;
    }
    else {
      pcVar1 = (char *)(uint)DAT_0080874e;
    }
    text_00 = st::mutable_c_string("%s%d");
  }
  pCVar2 = reinterpret_cast<LPSTR>(&DAT_00803520 + (uint)DAT_008067a1 * 0x200);
  /* ST_CALLSITE[005712BC]: CALL dword ptr [0x0085bde8] */
  st::external_00000080(pCVar2,text_00,text,pcVar1);
  if (DAT_008067a1 == 0x18) {
    DAT_008067a1 = 0;
    return pCVar2;
  }
  DAT_008067a1 = DAT_008067a1 + 1;
  return pCVar2;
}

// 00571320 FUN_00571320
#line 4 "decomp/ST.exe/functions/00571320/decomp.c"
/* [STPrototypeRepairApplier] Propagated parameter 1.
   Evidence: 00533D10 -> 00571320 @ 00534053 | 00533D10 -> 00571320 @ 0053515A

   [STReturnSemanticsApplier] ignored_eax_void.
   Evidence: all observed direct callers ignore the return register (ignored=3, used=0, unknown=0),
   and decompilation contains no value return */

void __thiscall st::fn_00571320(void *this,HWND param_1)

{
  char cVar1;
  uint uVar2;

  uVar2 = DAT_00807300 & 0xff;
  if (uVar2 == 2) {
    st::fn_004041C9((void *)((int)this + 0x38),st::machine_word_boundary_cast<undefined4>(param_1));
  }
  else if (((uVar2 == 4) || (uVar2 == 8)) && (g_soundManager_008033F0 != nullptr)) {
    cVar1 = STField<char>(this,0x112e);
    if (cVar1 == '\x01') {
      st::fn_00405C36(2);
      return;
    }
    if (cVar1 == '\x02') {
      st::fn_00405C36(1);
      return;
    }
    if (cVar1 == '\x03') {
      st::fn_00405C36(3);
      return;
    }
  }
  return;
}

// 005713B0 FUN_005713b0
#line 4 "decomp/ST.exe/functions/005713B0/decomp.c"
/* [STReturnSemanticsApplier] ignored_eax_void.
   Evidence: all observed direct callers ignore the return register (ignored=5, used=0), and
   decompilation contains no value return */

void __fastcall st::fn_005713B0(int param_1)

{
  uint uVar1;

  uVar1 = DAT_00807300 & 0xff;
  if (uVar1 == 2) {
    st::fn_00401C94((AnonShape_00566FF0_D4E50B19 *)(param_1 + 0x38));
    return;
  }
  if (((uVar1 == 4) || (uVar1 == 8)) && (g_soundManager_008033F0 != nullptr)) {
    st::fn_00403C01(g_soundManager_008033F0);
    return;
  }
  return;
}

// 005717E0 FUN_005717e0
#line 1 "decomp/ST.exe/functions/005717E0/decomp.c"

bool __stdcall st::fn_005717E0(char *param_1)

{
  if (param_1 == nullptr) {
    return false;
  }
  return *param_1 == '/';
}

// 00571810 FUN_00571810
#line 4 "decomp/ST.exe/functions/00571810/decomp.c"
bool __stdcall st::fn_00571810(char *param_1)

{
  byte bVar1;
  char **ppcVar2;
  byte *pbVar3;
  bool bVar4;

  if (param_1 == nullptr) {
    return false;
  }
  st::fn_0072E340(reinterpret_cast<char *>(&param_1),param_1,4);
  param_1 = (char *)((uint)param_1 & 0xffffff);
  st::fn_006B77E0(reinterpret_cast<char *>(&param_1),reinterpret_cast<byte *>(&param_1));
  pbVar3 = &DAT_007ca2e4;
  ppcVar2 = &param_1;
  while( true ) {
    bVar1 = *(byte *)ppcVar2;
    bVar4 = bVar1 < *pbVar3;
    if (bVar1 != *pbVar3) break;
    if (bVar1 == 0) {
      return true;
    }
    bVar1 = STField<byte>(ppcVar2,1);
    bVar4 = bVar1 < pbVar3[1];
    if (bVar1 != pbVar3[1]) break;
    ppcVar2 = (char **)((int)ppcVar2 + 2);
    pbVar3 = pbVar3 + 2;
    if (bVar1 == 0) {
      return true;
    }
  }
  return 1 - bVar4 == (uint)(bVar4 != 0);
}

// 005718D0 FUN_005718d0
#line 4 "decomp/ST.exe/functions/005718D0/decomp.c"
void __fastcall st::fn_005718D0(int param_1)

{
  int iVar2;
  int iVar1;
  CHAR local_164 [260];
  InternalExceptionFrame local_60;
  uint local_1c [4];
  int local_c;
  LPBITMAPINFO local_8;

  local_8 = (LPBITMAPINFO)0x0;
  /* ST_PSEUDO[raw_pointer_offset]: candidate structure field after proof; otherwise retain buffer arithmetic */
  if (*(int *)(param_1 + 0x4efa) == 0) {
    local_60.previous = g_currentExceptionFrame;
    g_currentExceptionFrame = &local_60;
    local_c = param_1;

    iVar1 = st::fn_0072D7F0(local_60.jumpBuffer,0);
    if (iVar1 == 0) {

      st::fn_006BD740(reinterpret_cast<int *>(g_ddxContext_008075A8));

      st::fn_006C4630
                (g_dDXContext_0080759C,g_dDXContext_0080759C->field_0044,local_1c);
      local_8 = st::fn_006C4880
                          (g_dDXContext_0080759C,0,0,g_nWidth_00806730,DAT_00806734,DAT_00806738);

      st::fn_006C44E0(g_dDXContext_0080759C,local_1c);
      iVar2 = local_c;
      if (st::machine_word_boundary_cast<uint>(local_8) != st::machine_word_boundary_cast<uint>((LPBITMAPINFO)0x0)) {
        /* ST_CALLSITE[00571992]: CALL dword ptr [0x0085bde8] */
        st::external_00000080(reinterpret_cast<LPSTR>(local_164),st::mutable_c_string("%sscr%03d.bmp"),local_c + 0x60,
                  (uint)STField<ushort>(local_c,0x1138));

        st::fn_006C4230(reinterpret_cast<LPCSTR>(local_164),local_8,(LPCVOID)0x0);
        STField<short>(iVar2,0x1138) = STField<short>(iVar2,0x1138) + 1;
        st::fn_006AB060(&local_8);
      }
      g_currentExceptionFrame = local_60.previous;
      return;
    }
    g_currentExceptionFrame = local_60.previous;
  }
  return;
}

// 00571A30 FUN_00571a30
#line 4 "decomp/ST.exe/functions/00571A30/decomp.c"
/* [STReturnSemanticsApplier] ignored_eax_void.
   Evidence: all observed direct callers ignore the return register (ignored=2, used=0), and
   decompilation contains no value return */

void __cdecl
st::fn_00571A30(RecoveredRecordView_00571A30_BA76E758 *param_1,
            RecoveredRecordView_00571A30_CCE71750 *param_2,char param_3)

{
  int iVar1;
  byte *puVar2;
  byte *puVar3;

  iVar1 = 0x10;
  if (param_3 != '\0') {
    puVar2 = reinterpret_cast<byte *>(&param_2->field_0x10);
    puVar3 = reinterpret_cast<byte *>(&param_1->field_0x299);
    for (; iVar1 != 0; iVar1 = iVar1 + -1) {
      *puVar3 = *puVar2;
      puVar2 = reinterpret_cast<byte *>((puVar2 + 1));
      puVar3 = reinterpret_cast<byte *>((puVar3 + 1));
    }
    param_1->field_02E6 = param_2->field_005D;
    param_1->field_02EA = param_2->field_0061;
    param_1->field_02EE = param_2->field_0065;
    puVar2 = reinterpret_cast<byte *>(&param_2[1].field_0x8);
    puVar3 = reinterpret_cast<byte *>(&param_1->field_0x11aa);
    memmove(puVar3, puVar2, 0x20); /* compiler REP MOVS byte copy */
    *(undefined4 *)param_1 = *(undefined4 *)param_2;
    STField<undefined4>(param_1,0x4) = STField<undefined4>(param_2,0x4);
    *(undefined4 *)&param_1->field_0x8 = *(undefined4 *)&param_2->field_0x8;
    *(undefined2 *)&param_1->field_0xc = *(undefined2 *)&param_2->field_0xc;
    param_1->field_000E = param_2->field_000E;
    param_1->field_02D9 = param_2->field_0x50;
    param_1->field_02DA = param_2->field_0051;
    param_1->field_02DB = param_2->field_0052;
    param_1->field_0x2dc = param_2->field_0053;
    param_1->field_02DD = param_2->field_0x54;
    param_1->field_02DE = param_2->field_0055;
    param_1->field_02DF = param_2->field_0056;
    param_1->field_0x2e0 = param_2->field_0057;
    param_1->field_02E1 = *(undefined4 *)&param_2->field_0x58;
    param_1->field_02E5 = param_2->field_0x5c;
    param_1->field_02F3 = param_2->field_006A;
    param_1->field_0x2f4 = param_2->field_006B;
    param_1->field_02F5 = *(undefined4 *)(param_2 + 1);
    param_1->field_02F2 = param_2->field_0069;
    param_1->field_11A6 = *(undefined4 *)((int)&param_2[1].field_0003 + 1);
    return;
  }
  puVar2 = reinterpret_cast<byte *>(&param_1->field_0x299);
  puVar3 = reinterpret_cast<byte *>(&param_2->field_0x10);
  for (; iVar1 != 0; iVar1 = iVar1 + -1) {
    *puVar3 = *puVar2;
    puVar2 = reinterpret_cast<byte *>((puVar2 + 1));
    puVar3 = reinterpret_cast<byte *>((puVar3 + 1));
  }
  param_2->field_005D = param_1->field_02E6;
  param_2->field_0061 = param_1->field_02EA;
  param_2->field_0065 = param_1->field_02EE;
  puVar2 = reinterpret_cast<byte *>(&param_1->field_0x11aa);
  puVar3 = reinterpret_cast<byte *>(&param_2[1].field_0x8);
  memmove(puVar3, puVar2, 0x20); /* compiler REP MOVS byte copy */
  *(undefined4 *)param_2 = *(undefined4 *)param_1;
  STField<undefined4>(param_2,0x4) = STField<undefined4>(param_1,0x4);
  *(undefined4 *)&param_2->field_0x8 = *(undefined4 *)&param_1->field_0x8;
  *(undefined2 *)&param_2->field_0xc = *(undefined2 *)&param_1->field_0xc;
  param_2->field_000E = param_1->field_000E;
  param_2->field_0x50 = param_1->field_02D9;
  param_2->field_0051 = param_1->field_02DA;
  param_2->field_0052 = param_1->field_02DB;
  param_2->field_0053 = param_1->field_0x2dc;
  param_2->field_0x54 = param_1->field_02DD;
  param_2->field_0055 = param_1->field_02DE;
  param_2->field_0056 = param_1->field_02DF;
  param_2->field_0057 = param_1->field_0x2e0;
  *(undefined4 *)&param_2->field_0x58 = param_1->field_02E1;
  param_2->field_0x5c = param_1->field_02E5;
  param_2->field_006A = param_1->field_02F3;
  param_2->field_006B = param_1->field_0x2f4;
  *(undefined4 *)(param_2 + 1) = param_1->field_02F5;
  param_2->field_0069 = param_1->field_02F2;
  *(undefined4 *)((int)&param_2[1].field_0003 + 1) = param_1->field_11A6;
  return;
}

// 00571C90 FUN_00571c90
#line 4 "decomp/ST.exe/functions/00571C90/decomp.c"
/* [STPrototypeApplier] Propagated return.
   Evidence: 00571C90 returns zeroed full register at 00571CB0 @ 00571CB3
   [STAbiConsistencyApplier] ecx_context_register target=function:-1: prototype=uint __stdcall
   FUN_00571c90(STSprGameObjC * context, int param_2) previous_return_type=/uint Evidence: incoming
   ECX reaches only unadjusted __thiscall receivers of /STSprGameObjC; receiver_calls=1; exact RET
   purge=4 matches declared stack bytes=4; sites=00571C98 -> STSprGameObjC::GetMessage
   receiver=/STSprGameObjC */

uint __stdcall st::fn_00571C90(STSprGameObjC *context,int param_2)

{
  int iVar1;

  /* ST_CALLSITE[00571C98]: CALL 0x00404f07; direct=00404F07 STSprGameObjC::GetMessage */
  iVar1 = st::fn_00404F07(context,st::storage_bit_cast<STMessage *>(param_2));
  if (iVar1 == 0xffff) {
    return 0xffff;
  }
  return 0;
}

// 00571CD0 FUN_00571cd0
#line 4 "decomp/ST.exe/functions/00571CD0/decomp.c"
/* [STReturnSemanticsApplier] typed_pointer_return.
   Evidence: all 1 value-return path(s) forward Listing variable param_1 with evidence-backed
   structure /SubmarineTitans/Recovered/PointerShapes/AnonShape_00571CD0_C1ECCB3F (current recovered
   extent=3568) */

RecoveredRecordView_00571CD0_140859AA * __fastcall
st::fn_00571CD0(RecoveredRecordView_00571CD0_140859AA *param_1)

{
  char cVar1;
  uint uVar2;
  char *pcVar4;
  char *pcVar5;

  uVar2 = 0xffffffff;
  *(undefined4 *)&param_1->field_0x8 = 0;
  *(undefined4 *)&param_1->field_0xc = 0;
  *(undefined4 *)&param_1->field_0x10 = 0;
  *(undefined4 *)&param_1->field_0x14 = 0;
  *(undefined4 *)param_1 = 0;
  *(undefined4 *)&param_1->field_0x4 = 0;
  param_1->field_0x28 = 0;
  param_1->field_0x12c = 0;
  param_1->field_0x438 = 0;
  param_1->field_0x230 = 0;
  param_1->field_0x334 = 0;
  param_1->field_0645 = 0;
  param_1->field_0x53c = 0;
  pcVar4 = &CHAR_N_007ca684;
  do {
    pcVar5 = pcVar4;
    if (uVar2 == 0) break;
    uVar2 = uVar2 - 1;
    pcVar5 = pcVar4 + 1;
    cVar1 = *pcVar4;
    pcVar4 = pcVar5;
  } while (cVar1 != '\0');
  uVar2 = ~uVar2;
  pcVar4 = pcVar5 + -uVar2;
  pcVar5 = (char *)&param_1->field_0x749;
  memmove(pcVar5, pcVar4, uVar2); /* compiler REP MOVS byte copy */
  param_1->field_0DEE = 0;
  param_1->field_0781 = 1;
  param_1->field_0DAE = 0;
  st::fn_00403760(reinterpret_cast<RecoveredRecordView_005739A0_CFCAF2B5 *>(param_1));
  return param_1;
}

// 00571DC0 FUN_00571dc0
#line 4 "decomp/ST.exe/functions/00571DC0/decomp.c"
uint __stdcall st::fn_00571DC0(void)

{
  UINT UVar1;
  int iVar2;
  uint local_14;
  uint local_10;
  ushort local_c;
  uint local_8;

  /* ST_CALLSITE[00571DC8]: CALL dword ptr [0x0085bc48] */
  UVar1 = st::external_00000047();
  local_10 = 0;
  local_14 = DAT_007ca690;
  local_c = 0;
  iVar2 = 0;
  do {
    local_8 = UVar1;
    if ((UVar1 & 1) != 0) {
      local_14 = STReplaceLowByte(st::storage_bit_cast<uint32_t>(static_cast<uint32_t>(local_14)), (uint8_t)((char)iVar2 + 'A'));
      /* ST_CALLSITE[00571DFA]: CALL ESI */
      UVar1 = st::external_0000004E((LPCSTR)&local_14);
      if (UVar1 == 5) break;
    }
    UVar1 = local_8 >> 1;
    iVar2 = iVar2 + 1;
  } while (iVar2 < 0x20);
  return STReplaceLowByte(st::storage_bit_cast<uint32_t>(static_cast<uint32_t>(UVar1)), (uint8_t)((CHAR)local_14));
}

// 00571E40 FUN_00571e40
#line 4 "decomp/ST.exe/functions/00571E40/decomp.c"
/* WARNING: Type propagation algorithm not settling */
/* [STPrototypeApplier] Propagated parameter 1.
   Evidence: 00571E40 -> EXTERNAL:000000C4 @ 0057229A */

undefined4 __thiscall st::fn_00571E40(void *this,LPDWORD lpcbData)

{
  LPBYTE pBVar1;
  uint *lpData;
  char cVar2;
  byte bVar3;
  LSTATUS LVar4;
  UINT UVar5;
  uint uVar6;
  uint uVar7;
  int iVar8;
  code *pcVar9;
  byte *pbVar10;
  char *pcVar12;
  char *pcVar13;
  bool bVar14;
  CHAR local_124 [260];
  uint local_20;
  CHAR local_1c;
  undefined3 uStack_1b;
  uint local_18;
  ushort local_14;
  byte local_11;
  DWORD local_10 [2];
  HKEY local_8;

  /* ST_CALLSITE[00571E5C]: CALL dword ptr [0x0085b958] */
  LVar4 = st::external_000000C5((HKEY)&DAT_80000001,st::pointer_boundary_cast<LPCSTR>("SOFTWARE\\Ellipse Studios\\Submarine Titans\\Directories"),reinterpret_cast<PHKEY>(&local_8));
  pcVar9 = reinterpret_cast<code *>(PTR_RegQueryValueExA_0085b954);
  if (LVar4 != 0) goto cf_common_exit_0057238D;
  pBVar1 = (LPBYTE)((int)this + 0x28);
  local_10[1] = 0x104;
  /* ST_CALLSITE[00571E8D]: CALL ESI */
  LVar4 = st::external_000000C4(local_8,st::pointer_boundary_cast<LPCSTR>("MainPath"),(LPDWORD)0x0,reinterpret_cast<LPDWORD>(local_10),pBVar1,reinterpret_cast<LPDWORD>(local_10 + 1));
  if (LVar4 != 0) {
    /* ST_CALLSITE[00571E97]: CALL dword ptr [0x0085b968] */
    st::external_000000C9(local_8);
    return 0;
  }
  st::fn_006B8280(reinterpret_cast<char *>(pBVar1),reinterpret_cast<char *>(pBVar1));
  local_11 = STField<undefined1>(this,0x2b);
  STField<undefined1>(this,0x2b) = 0;
  /* ST_CALLSITE[00571EBA]: CALL dword ptr [0x0085bc64] */
  UVar5 = st::external_0000004E((LPCSTR)pBVar1);
  STField<undefined1>(this,0x2b) = local_11;
  if (UVar5 != 3) {
    /* ST_CALLSITE[00571ECF]: CALL dword ptr [0x0085b968] */
    st::external_000000C9(local_8);
    return 0;
  }
  pBVar1 = (LPBYTE)((int)this + 300);
  local_10[1] = 0x104;
  /* ST_CALLSITE[00571F01]: CALL ESI */
  LVar4 = st::external_000000C4(local_8,st::pointer_boundary_cast<LPCSTR>("VideoPath"),(LPDWORD)0x0,reinterpret_cast<LPDWORD>(local_10),pBVar1,reinterpret_cast<LPDWORD>(local_10 + 1));
  if (LVar4 != 0) goto cf_common_exit_0057238D;
  st::fn_006B8280(reinterpret_cast<char *>(pBVar1),reinterpret_cast<char *>(pBVar1));
  pBVar1 = (LPBYTE)((int)this + 0x438);
  local_10[1] = 0x104;
  /* ST_CALLSITE[00571F33]: CALL ESI */
  LVar4 = st::external_000000C4(local_8,st::pointer_boundary_cast<LPCSTR>("DataPath"),(LPDWORD)0x0,reinterpret_cast<LPDWORD>(local_10),pBVar1,reinterpret_cast<LPDWORD>(local_10 + 1));
  if (LVar4 != 0) {
    /* ST_CALLSITE[00571F3D]: CALL dword ptr [0x0085b968] */
    st::external_000000C9(local_8);
    return 0;
  }
  st::fn_006B8280(reinterpret_cast<char *>(pBVar1),reinterpret_cast<char *>(pBVar1));
  pBVar1 = (LPBYTE)((int)this + 0x230);
  local_10[1] = 0x104;
  /* ST_CALLSITE[00571F76]: CALL ESI */
  LVar4 = st::external_000000C4(local_8,st::pointer_boundary_cast<LPCSTR>("SoundPath"),(LPDWORD)0x0,reinterpret_cast<LPDWORD>(local_10),pBVar1,reinterpret_cast<LPDWORD>(local_10 + 1));
  if (LVar4 != 0) {
    /* ST_CALLSITE[00571F80]: CALL dword ptr [0x0085b968] */
    st::external_000000C9(local_8);
    return 0;
  }
  st::fn_006B8280(reinterpret_cast<char *>(pBVar1),reinterpret_cast<char *>(pBVar1));
  pBVar1 = (LPBYTE)((int)this + 0x334);
  local_10[1] = 0x104;
  /* ST_CALLSITE[00571FB9]: CALL ESI */
  LVar4 = st::external_000000C4(local_8,st::pointer_boundary_cast<LPCSTR>("MusicPath"),(LPDWORD)0x0,reinterpret_cast<LPDWORD>(local_10),pBVar1,reinterpret_cast<LPDWORD>(local_10 + 1));
  if (LVar4 != 0) goto cf_common_exit_0057238D;
  st::fn_006B8280(reinterpret_cast<char *>(pBVar1),reinterpret_cast<char *>(pBVar1));
  pBVar1 = (LPBYTE)((int)this + 0x53c);
  local_10[1] = 0x104;
  /* ST_CALLSITE[00571FEB]: CALL ESI */
  LVar4 = st::external_000000C4(local_8,st::pointer_boundary_cast<LPCSTR>("InstPath"),(LPDWORD)0x0,reinterpret_cast<LPDWORD>(local_10),pBVar1,reinterpret_cast<LPDWORD>(local_10 + 1));
  if (LVar4 != 0) {
    /* ST_CALLSITE[00571FF5]: CALL dword ptr [0x0085b968] */
    st::external_000000C9(local_8);
    return 0;
  }
  st::fn_006B8280(reinterpret_cast<char *>(pBVar1),reinterpret_cast<char *>(pBVar1));
  /* ST_CALLSITE[00572017]: CALL EDI */
  st::external_000000C9(local_8);
  /* ST_CALLSITE[0057202F]: CALL dword ptr [0x0085bde8] */
  st::external_00000080(reinterpret_cast<LPSTR>(local_124),st::mutable_c_string("%s%s"),(int)this + 0x28,st_global_0079B0CC);
  /* ST_CALLSITE[00572041]: CALL dword ptr [0x0085bc7c] */
  st::external_00000054(reinterpret_cast<LPCSTR>(local_124),(LPSECURITY_ATTRIBUTES)0x0);
  /* ST_CALLSITE[00572055]: CALL dword ptr [0x0085b958] */
  LVar4 = st::external_000000C5((HKEY)&DAT_80000001,st::pointer_boundary_cast<LPCSTR>("SOFTWARE\\Ellipse Studios\\Submarine Titans\\Version"),reinterpret_cast<PHKEY>(&local_8));
  if (LVar4 != 0) {
LAB_00572086:
    /* ST_CALLSITE[0057208A]: CALL EDI */
    st::external_000000C9(local_8);
    return 0;
  }
  local_10[1] = 4;
  /* ST_CALLSITE[00572080]: CALL ESI */
  LVar4 = st::external_000000C4(local_8,st::pointer_boundary_cast<LPCSTR>("Version"),(LPDWORD)0x0,reinterpret_cast<LPDWORD>(local_10),
                           (LPBYTE)((int)this + 0x77d),reinterpret_cast<LPDWORD>(local_10 + 1));
  if (LVar4 != 0) goto LAB_00572086;
  lpData = (uint *)((int)this + 0x779);
  local_10[1] = 4;
  /* ST_CALLSITE[005720B8]: CALL ESI */
  LVar4 = st::external_000000C4(local_8,reinterpret_cast<LPCSTR>(&DAT_007ca4f8),(LPDWORD)0x0,reinterpret_cast<LPDWORD>(local_10),(LPBYTE)lpData,reinterpret_cast<LPDWORD>(local_10 + 1));
  if (LVar4 != 0) goto cf_common_exit_0057238D;
  uVar6 = *lpData >> 0x10;
  if (uVar6 < 0xdeb1) {
    if (((uVar6 != 0xdeb0) && (uVar6 != 0xd0dd)) && ((uVar6 < 0xddd1 || (0xddd2 < uVar6)))) {
LAB_005720f0:
      *lpData = *lpData | 0xd0ddffff;
    }
  }
  else if (uVar6 != 0xffff) goto LAB_005720f0;
  local_10[1] = 0x104;
  /* ST_CALLSITE[00572119]: CALL ESI */
  LVar4 = st::external_000000C4(local_8,st::pointer_boundary_cast<LPCSTR>("Folder"),(LPDWORD)0x0,reinterpret_cast<LPDWORD>(local_10),
                           (LPBYTE)((int)this + 0x645),reinterpret_cast<LPDWORD>(local_10 + 1));
  if (LVar4 != 0) {
    /* ST_CALLSITE[00572123]: CALL dword ptr [0x0085b968] */
    st::external_000000C9(local_8);
    return 0;
  }
  local_10[1] = 0x30;
  /* ST_CALLSITE[00572155]: CALL ESI */
  LVar4 = st::external_000000C4(local_8,reinterpret_cast<LPCSTR>(&DAT_007ca508),(LPDWORD)0x0,reinterpret_cast<LPDWORD>(local_10),(LPBYTE)((int)this + 0x749),
                           reinterpret_cast<LPDWORD>(local_10 + 1));
  if (LVar4 != 0) {
    uVar6 = 0xffffffff;
    pcVar12 = &CHAR_N_007ca684;
    do {
      pcVar13 = pcVar12;
      if (uVar6 == 0) break;
      uVar6 = uVar6 - 1;
      pcVar13 = pcVar12 + 1;
      cVar2 = *pcVar12;
      pcVar12 = pcVar13;
    } while (cVar2 != '\0');
    uVar6 = ~uVar6;
    pcVar12 = pcVar13 + -uVar6;
    pcVar13 = (char *)((int)this + 0x749);
    for (uVar7 = uVar6 >> 2; uVar7 != 0; uVar7 = uVar7 - 1) {
      *(undefined4 *)pcVar13 = *(undefined4 *)pcVar12;
      pcVar12 = pcVar12 + 4;
      pcVar13 = pcVar13 + 4;
    }
    for (uVar6 = uVar6 & 3; pcVar9 = reinterpret_cast<code *>(PTR_RegQueryValueExA_0085b954), uVar6 != 0; uVar6 = uVar6 - 1) {
      *pcVar13 = *pcVar12;
      pcVar12 = pcVar12 + 1;
      pcVar13 = pcVar13 + 1;
    }
  }
  memset((void *)((int)this + 0x785), 0, 0x40); /* compiler bulk-zero initialization */
  local_10[1] = 0x40;
  /* ST_CALLSITE[005721B3]: CALL ESI */
  iVar8 = (*pcVar9)(local_8,"LastPlayer",0,local_10,(undefined4 *)((int)this + 0x785),
                    local_10 + 1);
  if (iVar8 == 0) {
    local_10[1] = 4;
    /* ST_CALLSITE[005721DE]: CALL ESI */
    iVar8 = (*pcVar9)(local_8,"CharSet",0,local_10,(int)this + 0x781,local_10 + 1);
    if (iVar8 != 0) {
      /* ST_CALLSITE[005721E8]: CALL dword ptr [0x0085b968] */
      st::external_000000C9(local_8);
      return 0;
    }
    memset((void *)((int)this + 0xdae), 0, 0x40); /* compiler bulk-zero initialization */
    local_10[1] = 0x40;
    /* ST_CALLSITE[00572225]: CALL ESI */
    iVar8 = (*pcVar9)(local_8,"Server",0,local_10,(undefined4 *)((int)this + 0xdae),
                      local_10 + 1);
    if (iVar8 == 0) {
      if (((uint)lpcbData & 2) != 0) {
        local_20 = 0x100;
        /* ST_CALLSITE[00572254]: CALL ESI */
        iVar8 = (*pcVar9)(local_8,"Editor",0,local_10,&DAT_008071f8,&local_20);
        if (iVar8 != 0) {
          /* ST_CALLSITE[0057225E]: CALL dword ptr [0x0085b968] */
          st::external_000000C9(local_8);
          return 0;
        }
      }
      if (((uint)lpcbData & 1) != 0) {
        lpcbData = (LPDWORD)0x5;
        /* ST_CALLSITE[0057229A]: CALL ESI */
        iVar8 = (*pcVar9)(local_8,"CDAudioDrive",0,local_10,(int)this + 0x640,&lpcbData);
        if (iVar8 != 0) {
          /* ST_CALLSITE[005722A4]: CALL dword ptr [0x0085b968] */
          st::external_000000C9(local_8);
          return 0;
        }
        pcVar12 = &CHAR_N_007ca694;
        pbVar10 = (byte *)((int)this + 0x640);
        do {
          bVar3 = *pbVar10;
          bVar14 = bVar3 < (byte)*pcVar12;
          if (bVar3 != *pcVar12) {
LAB_005722e8:
            iVar8 = (1 - (uint)bVar14) - (uint)(bVar14 != 0);
            goto LAB_005722ed;
          }
          if (bVar3 == 0) break;
          bVar3 = pbVar10[1];
          bVar14 = bVar3 < (byte)pcVar12[1];
          if (bVar3 != pcVar12[1]) goto LAB_005722e8;
          pbVar10 = pbVar10 + 2;
          pcVar12 = pcVar12 + 2;
        } while (bVar3 != 0);
        iVar8 = 0;
LAB_005722ed:
        if (iVar8 != 0) {
          local_18 = 0;
          local_14 = 0;
          auto _local_1c = STReplaceLowByte(st::storage_bit_cast<uint32_t>(static_cast<uint32_t>(DAT_007ca690)), (uint8_t)(STField<undefined1>(this,0x640)));
          /* ST_CALLSITE[0057230F]: CALL dword ptr [0x0085bc64] */
          UVar5 = st::external_0000004E(reinterpret_cast<LPCSTR>(&local_1c));
          if (UVar5 == 5) {
            uVar6 = 0xffffffff;
            pcVar12 = (char *)&local_1c;
            do {
              pcVar13 = pcVar12;
              if (uVar6 == 0) break;
              uVar6 = uVar6 - 1;
              pcVar13 = pcVar12 + 1;
              cVar2 = *pcVar12;
              pcVar12 = pcVar13;
            } while (cVar2 != '\0');
            uVar6 = ~uVar6;
            pcVar12 = pcVar13 + -uVar6;
            pcVar13 = (char *)((int)this + 0x640);
            for (uVar7 = uVar6 >> 2; uVar7 != 0; uVar7 = uVar7 - 1) {
              *(undefined4 *)pcVar13 = *(undefined4 *)pcVar12;
              pcVar12 = pcVar12 + 4;
              pcVar13 = pcVar13 + 4;
            }
          }
          else {
            uVar6 = 0xffffffff;
            pcVar12 = &CHAR_N_007ca694;
            do {
              pcVar13 = pcVar12;
              if (uVar6 == 0) break;
              uVar6 = uVar6 - 1;
              pcVar13 = pcVar12 + 1;
              cVar2 = *pcVar12;
              pcVar12 = pcVar13;
            } while (cVar2 != '\0');
            uVar6 = ~uVar6;
            pcVar12 = pcVar13 + -uVar6;
            pcVar13 = (char *)((int)this + 0x640);
            for (uVar7 = uVar6 >> 2; uVar7 != 0; uVar7 = uVar7 - 1) {
              *(undefined4 *)pcVar13 = *(undefined4 *)pcVar12;
              pcVar12 = pcVar12 + 4;
              pcVar13 = pcVar13 + 4;
            }
          }
          for (uVar6 = uVar6 & 3; uVar6 != 0; uVar6 = uVar6 - 1) {
            *pcVar13 = *pcVar12;
            pcVar12 = pcVar12 + 1;
            pcVar13 = pcVar13 + 1;
          }
          st::fn_006B78C0((char *)((int)this + 0x640),(char *)((int)this + 0x640));
        }
        st::fn_004026A8(static_cast<RecoveredReceiver_00573260 *>(this));
      }
      /* ST_CALLSITE[00572379]: CALL dword ptr [0x0085b968] */
      st::external_000000C9(local_8);
      return 1;
    }
  }
cf_common_exit_0057238D:
  /* ST_CALLSITE[00572391]: CALL dword ptr [0x0085b968] */
  st::external_000000C9(local_8);
  return 0;
}

// 00572510 FUN_00572510
#line 4 "decomp/ST.exe/functions/00572510/decomp.c"
/* WARNING: Removing unreachable block (ram,0x00572660) */
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* [STReturnSemanticsApplier] ignored_eax_void.
   Evidence: all observed direct callers ignore the return register (ignored=2, used=0), and
   decompilation contains no value return */

void __fastcall st::fn_00572510(RecoveredRecordView_00572510_EB02076B *param_1)

{
  char cVar1;
  byte bVar2;
  RecoveredRecordView_00572510_EB02076B *this;
  HANDLE hFindFile;
  BOOL BVar3;
  int iVar4;
  cMf32 *this_00;
  ushort *puVar4;
  char *pcVar5;
  int iVar6;
  uint uVar7;
  uint uVar8;
  char *pcVar10;
  int iVar11;
  byte *pbVar12;
  bool bVar13;
  _WIN32_FIND_DATAA local_29c;
  byte local_15c [260];
  InternalExceptionFrame local_58;
  cMf32 *local_14;
  RecoveredRecordView_00572510_EB02076B *local_10;
  int local_c;
  char *local_8;

  local_8 = &param_1->field_0785;
  local_c = 0;
  param_1->field_0DEE = 0;
  if (param_1->field_0785 != '\0') {
    local_10 = param_1;
    /* ST_CALLSITE[0057255D]: CALL dword ptr [0x0085bde8] */
    st::external_00000080((LPSTR)local_15c,st::mutable_c_string("%s%s%s"),&param_1->field_0x28,st_global_0079B0CC,
              local_8);
    /* ST_CALLSITE[00572574]: CALL dword ptr [0x0085bcec] */
    hFindFile = st::external_00000070((LPCSTR)local_15c,reinterpret_cast<LPWIN32_FIND_DATAA>(&local_29c));
    if (st::machine_word_boundary_cast<uint>(hFindFile) != st::machine_word_boundary_cast<uint>((HANDLE)0xffffffff)) {
      do {
        if (((byte)local_29c.dwFileAttributes & 0x10) != 0) {
          local_c = 1;
          break;
        }
        /* ST_CALLSITE[00572599]: CALL dword ptr [0x0085bcf0] */
        BVar3 = st::external_00000071(hFindFile,reinterpret_cast<LPWIN32_FIND_DATAA>(&local_29c));
      } while (BVar3 != 0);
    }
    if (st::machine_word_boundary_cast<uint>(hFindFile) != st::machine_word_boundary_cast<uint>((HANDLE)0xffffffff)) {
      /* ST_CALLSITE[005725B2]: CALL dword ptr [0x0085bcf4] */
      st::external_00000072(hFindFile);
    }
    if (local_c != 0) {
      /* ST_CALLSITE[005725E2]: CALL dword ptr [0x0085bde8] */
      st::external_00000080((LPSTR)local_15c,st::mutable_c_string("%s%s%s\\%s"),&param_1->field_0x28,st_global_0079B0CC,
                local_8,PTR_s_PL_LOG_0079b0d0);
      local_58.previous = g_currentExceptionFrame;
      g_currentExceptionFrame = &local_58;

      iVar4 = st::fn_0072D7F0(local_58.jumpBuffer,0);
      if (iVar4 == 0) {
        /* ST_CALLSITE[0057261E]: CALL 0x006f0ec0; direct=006F0EC0 Library::Ourlib::MF32INT::FUN_006f0ec0; [STCallResultViewApplier] readability_validated; exact direct-call result=pointer:/cMf32; signature=__cdecl;pointer:/cMf32;/uint;pointer:/byte;/int;/uint;/uint */
        this_00 = st::pointer_boundary_cast<cMf32 *>(st::fn_006F0EC0(0x345,local_15c,0,0,0));
        this = local_10;
        if (this_00 != nullptr) {
          local_8 = (char *)&DAT_008072f8;
          local_14 = this_00;
          st::fn_006F1CE0(this_00,0xc,PTR_s_OPTIONS_PLAYER_0079b0d4,reinterpret_cast<int *>(&local_8),1);
          st::fn_00403760(reinterpret_cast<RecoveredRecordView_005739A0_CFCAF2B5 *>(this));
          local_8 = (char *)&this->field_0x80e;
          st::fn_006F1CE0(this_00,0xc,PTR_s_ACCKEYS_PLAYER_0079b0d8,reinterpret_cast<int *>(&local_8),1);
          local_8 = (char *)&this->field_0xd86;
          st::fn_006F1CE0(this_00,0xc,PTR_s_AIKEYS_PLAYER_0079b0dc,reinterpret_cast<int *>(&local_8),1);
          local_8 = (char *)&this->field_0x99e;
          st::fn_006F1CE0(this_00,0xc,PTR_s_SYSKEYS_PLAYER_0079b0e0,reinterpret_cast<int *>(&local_8),1);
          local_8 = (char *)&this->field_0xc1e;
          st::fn_006F1CE0(this_00,0xc,PTR_s_MOUKEYS_PLAYER_0079b0e4,reinterpret_cast<int *>(&local_8),1);
          local_8 = (char *)&this->field_0x7c5;
          this->field_0DEE = 1;
          memset((void *)local_8, 0, 0x40); /* compiler bulk-zero initialization */
          *(undefined4 *)&this->field_0x805 = 0;
          *(undefined4 *)&this->field_0x809 = 0;
          this->field_0x80d = 0;
          puVar4 = st::fn_006F1CE0(this_00,0xc,PTR_s_LASTLOG_0079b0e8,reinterpret_cast<int *>(&local_8),0);
          if (((puVar4 == nullptr) &&
              (st::machine_word_boundary_cast<uint>(this) != st::machine_word_boundary_cast<uint>((RecoveredRecordView_00572510_EB02076B *)0xfffff83b))) &&
             (&this->field_0785 != nullptr)) {
            uVar7 = 0xffffffff;
            pcVar5 = &this->field_0785;
            do {
              pcVar10 = pcVar5;
              if (uVar7 == 0) break;
              uVar7 = uVar7 - 1;
              pcVar10 = pcVar5 + 1;
              cVar1 = *pcVar5;
              pcVar5 = pcVar10;
            } while (cVar1 != '\0');
            uVar7 = ~uVar7;
            pcVar5 = pcVar10 + -uVar7;
            pcVar10 = (char *)&this->field_0x7c5;
            for (uVar8 = uVar7 >> 2; uVar8 != 0; uVar8 = uVar8 - 1) {
              *(undefined4 *)pcVar10 = *(undefined4 *)pcVar5;
              pcVar5 = pcVar5 + 4;
              pcVar10 = pcVar10 + 4;
            }
            for (uVar7 = uVar7 & 3; this_00 = local_14, uVar7 != 0; uVar7 = uVar7 - 1) {
              *pcVar10 = *pcVar5;
              pcVar5 = pcVar5 + 1;
              pcVar10 = pcVar10 + 1;
            }
          }
          iVar11 = 0;
          local_8 = (char *)&this->field_0x805;
          st::fn_006F1CE0(this_00,0xc,PTR_s_LASTPSW_0079b0ec,reinterpret_cast<int *>(&local_8),0);
          iVar6 = _DAT_008072f8;
          _DAT_008072f8 = 0;
          _DAT_008072fc = 0x82;
          uVar7 = 0;
          do {
            iVar11 = iVar11 + (uint)(byte)(&DAT_008072f8)[uVar7];
            uVar7 = uVar7 + 1;
          } while (uVar7 < 0x82);
          if (iVar11 != iVar6) {
            st::fn_00404769(this,(LPDWORD)0x0,(PHKEY)0x1);
          }
          pcVar5 = &CHAR_N_007ca694;
          pbVar12 = &this->field_0x640;
          do {
            bVar2 = *pbVar12;
            bVar13 = bVar2 < (byte)*pcVar5;
            if (bVar2 != *pcVar5) {
LAB_005727ec:
              iVar6 = (1 - (uint)bVar13) - (uint)(bVar13 != 0);
              goto LAB_005727f1;
            }
            if (bVar2 == 0) break;
            bVar2 = pbVar12[1];
            bVar13 = bVar2 < (byte)pcVar5[1];
            if (bVar2 != pcVar5[1]) goto LAB_005727ec;
            pbVar12 = pbVar12 + 2;
            pcVar5 = pcVar5 + 2;
          } while (bVar2 != 0);
          iVar6 = 0;
LAB_005727f1:
          if ((iVar6 == 0) && ((char)DAT_00807300 == '\x02')) {
            STPiece<0,1>(DAT_00807300) = '\x01';
          }
          st::fn_00403D00();
          st::fn_006F1170(this_00);
        }
        g_currentExceptionFrame = local_58.previous;
        local_10 = this;
      }
      else {
        g_currentExceptionFrame = local_58.previous;
        local_c = 0;
      }
      param_1 = local_10;
      if (local_c != 0) {
        return;
      }
    }
    param_1->field_0DEE = 0;
  }
  return;
}

// 00572920 FUN_00572920
#line 4 "decomp/ST.exe/functions/00572920/decomp.c"
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4 __thiscall st::fn_00572920(void *this,byte param_1)

{
  void *pvVar1;
  uint uVar2;
  LSTATUS LVar3;
  uint uVar4;
  int iVar5;
  cMf32 *this_00;
  byte local_158 [260];
  InternalExceptionFrame local_54;
  void *local_10;
  uint local_c;
  HKEY local_8;

  local_c = 1;
  local_10 = this;
  if ((param_1 & 1) != 0) {
    /* ST_CALLSITE[00572958]: CALL EBX */
    LVar3 = st::external_000000C5((HKEY)&DAT_80000001,st::pointer_boundary_cast<LPCSTR>("SOFTWARE\\Ellipse Studios\\Submarine Titans\\Version"),reinterpret_cast<PHKEY>(&local_8));
    if (LVar3 == 0) {
      /* ST_CALLSITE[00572972]: CALL dword ptr [0x0085b95c] */
      st::external_000000C6(local_8,st::pointer_boundary_cast<LPCSTR>("LastPlayer"),0,1,(BYTE *)((int)this + 0x785),0x40);
    }
    /* ST_CALLSITE[0057297C]: CALL dword ptr [0x0085b968] */
    st::external_000000C9(local_8);
    _DAT_008072f8 = 0;
    _DAT_008072fc = 0x82;
    uVar4 = 0;
    do {
      _DAT_008072f8 = _DAT_008072f8 + (uint)(byte)(&DAT_008072f8)[uVar4];
      uVar4 = uVar4 + 1;
    } while (uVar4 < 0x82);
    /* ST_CALLSITE[005729D6]: CALL ESI */
    st::external_00000080((LPSTR)local_158,st::mutable_c_string("%s%s%s"),(int)this + 0x28,st_global_0079B0CC,
              (int)this + 0x785);
    /* ST_CALLSITE[005729E4]: CALL dword ptr [0x0085bc7c] */
    st::external_00000054((LPCSTR)local_158,(LPSECURITY_ATTRIBUTES)0x0);
    /* ST_CALLSITE[00572A04]: CALL ESI */
    st::external_00000080((LPSTR)local_158,st::mutable_c_string("%s\\%s"),local_158,PTR_s_PL_LOG_0079b0d0);
    local_54.previous = g_currentExceptionFrame;
    g_currentExceptionFrame = &local_54;

    iVar5 = st::fn_0072D7F0(local_54.jumpBuffer,0);
    if (iVar5 == 0) {
      /* ST_CALLSITE[00572A3E]: CALL 0x006f0ec0; direct=006F0EC0 Library::Ourlib::MF32INT::FUN_006f0ec0; [STCallResultViewApplier] readability_validated; exact direct-call result=pointer:/cMf32; signature=__cdecl;pointer:/cMf32;/uint;pointer:/byte;/int;/uint;/uint */
      this_00 = st::pointer_boundary_cast<cMf32 *>(st::fn_006F0EC0(0x345,local_158,2,0,0));
      if (this_00 != nullptr) {

        st::fn_006F13F0(this_00,0xc,PTR_s_OPTIONS_PLAYER_0079b0d4,&DAT_008072f8,0x82,nullptr
                      ,'\0',nullptr);
        pvVar1 = local_10;

        st::fn_006F13F0(this_00,0xc,PTR_s_LASTLOG_0079b0e8,(byte *)((int)local_10 + 0x7c5),0x40,
                      nullptr,'\0',nullptr);

        st::fn_006F13F0(this_00,0xc,PTR_s_LASTPSW_0079b0ec,(byte *)((int)pvVar1 + 0x805),9,
                      nullptr,'\0',nullptr);
        st::fn_006F1170(this_00);
      }
      g_currentExceptionFrame = local_54.previous;
    }
    else {
      g_currentExceptionFrame = local_54.previous;
      local_c = 0;
    }
  }
  uVar2 = local_c;
  if ((param_1 & 2) != 0) {
    /* ST_CALLSITE[00572AE5]: CALL EBX */
    LVar3 = st::external_000000C5((HKEY)&DAT_80000001,st::pointer_boundary_cast<LPCSTR>("SOFTWARE\\Ellipse Studios\\Submarine Titans"),reinterpret_cast<PHKEY>(&local_8));
    if (LVar3 == 0) {
      /* ST_CALLSITE[00572B01]: CALL dword ptr [0x0085b95c] */
      st::external_000000C6(local_8,st::pointer_boundary_cast<LPCSTR>("Editor"),0,3,reinterpret_cast<BYTE *>(&DAT_008071f8),0x100);
    }
    /* ST_CALLSITE[00572B0B]: CALL dword ptr [0x0085b968] */
    st::external_000000C9(local_8);
  }
  return uVar2;
}

// 00572BA0 FUN_00572ba0
#line 4 "decomp/ST.exe/functions/00572BA0/decomp.c"
undefined4 __fastcall st::fn_00572BA0(int param_1)

{
  int iVar2;
  int iVar1;
  cMf32 *this;
  byte local_154 [260];
  InternalExceptionFrame local_50;
  int local_c;
  uint local_8;
  local_8 = 1;
  local_c = param_1;
  /* ST_CALLSITE[00572BD8]: CALL dword ptr [0x0085bde8] */
  st::external_00000080((LPSTR)local_154,st::mutable_c_string("%s%s%s\\%s"),param_1 + 0x28,st_global_0079B0CC,
            param_1 + 0x785,PTR_s_PL_LOG_0079b0d0);
  local_50.previous = g_currentExceptionFrame;
  g_currentExceptionFrame = &local_50;

  iVar1 = st::fn_0072D7F0(local_50.jumpBuffer,0);
  if (iVar1 == 0) {
    /* ST_CALLSITE[00572C15]: CALL 0x006f0ec0; direct=006F0EC0 Library::Ourlib::MF32INT::FUN_006f0ec0; [STCallResultViewApplier] readability_validated; exact direct-call result=pointer:/cMf32; signature=__cdecl;pointer:/cMf32;/uint;pointer:/byte;/int;/uint;/uint */
    this = st::pointer_boundary_cast<cMf32 *>(st::fn_006F0EC0(0x345,local_154,2,0,0));
    iVar2 = local_c;
    if (this != nullptr) {

      st::fn_006F13F0(this,0xc,PTR_s_AIKEYS_PLAYER_0079b0dc,(byte *)(local_c + 0xd86),0x28,
                    nullptr,'\0',nullptr);

      st::fn_006F13F0(this,0xc,PTR_s_ACCKEYS_PLAYER_0079b0d8,(byte *)(iVar2 + 0x80e),400,
                    nullptr,'\0',nullptr);

      st::fn_006F13F0(this,0xc,PTR_s_SYSKEYS_PLAYER_0079b0e0,(byte *)(iVar2 + 0x99e),0x140,
                    nullptr,'\0',nullptr);

      st::fn_006F13F0(this,0xc,PTR_s_MOUKEYS_PLAYER_0079b0e4,(byte *)(iVar2 + 0xc1e),0x78,
                    nullptr,'\0',nullptr);
      st::fn_006F1170(this);
    }
    g_currentExceptionFrame = local_50.previous;
    return local_8;
  }
  g_currentExceptionFrame = local_50.previous;
  return 0;
}

// 00572D30 FUN_00572d30
#line 4 "decomp/ST.exe/functions/00572D30/decomp.c"
/* [STPrototypeApplier] Propagated parameter 1.
   Evidence: 00572D30 -> EXTERNAL:000000C6 @ 00573032

   [STPrototypeApplier] Propagated parameter 2.
   Evidence: 00572D30 -> EXTERNAL:000000C6 @ 00573001 */

undefined4 __thiscall st::fn_00572D30(void *this,BYTE *param_1,BYTE *param_2)

{
  char *pcVar1;
  char cVar2;
  LSTATUS LVar3;
  uint uVar4;
  UINT UVar4;
  int iVar5;
  uint uVar6;
  uint uVar7;
  char *pcVar8;
  char *pcVar9;
  code *pcVar10;
  char *pcVar11;
  uint local_1c [2];
  ushort local_14;
  char *local_10;
  char *local_c;
  HKEY local_8;

  /* ST_CALLSITE[00572D49]: CALL dword ptr [0x0085b960] */
  LVar3 = st::external_000000C7((HKEY)&DAT_80000002,st::pointer_boundary_cast<LPCSTR>("SOFTWARE\\Ellipse Studios\\Submarine Titans\\Version"),reinterpret_cast<PHKEY>(&local_8));
  pcVar10 = reinterpret_cast<code *>(PTR_RegSetValueExA_0085b95c);
  if (LVar3 == 0) {
    /* ST_CALLSITE[00572D72]: CALL ESI */
    LVar3 = st::external_000000C6(local_8,reinterpret_cast<LPCSTR>(&DAT_007ca4f8),0,4,(BYTE *)((int)this + 0x779),4);
    if ((((LVar3 == 0) &&
         /* ST_CALLSITE[00572D91]: CALL ESI */
         (LVar3 = st::external_000000C6(local_8,st::pointer_boundary_cast<LPCSTR>("Version"),0,4,(BYTE *)((int)this + 0x77d),4),
         LVar3 == 0)) &&
        /* ST_CALLSITE[00572DB3]: CALL ESI */
        (LVar3 = st::external_000000C6(local_8,st::pointer_boundary_cast<LPCSTR>("Folder"),0,1,(BYTE *)((int)this + 0x645),0x104),
        LVar3 == 0)) &&
       /* ST_CALLSITE[00572DD2]: CALL ESI */
       ((LVar3 = st::external_000000C6(local_8,reinterpret_cast<LPCSTR>(&DAT_007ca508),0,1,(BYTE *)((int)this + 0x749),0x30),
        LVar3 == 0 &&
        /* ST_CALLSITE[00572DF1]: CALL ESI */
        (LVar3 = st::external_000000C6(local_8,st::pointer_boundary_cast<LPCSTR>("LastPlayer"),0,1,(BYTE *)((int)this + 0x785),0x40),
        LVar3 == 0)))) {
      if (param_1 != nullptr) {
        local_1c[0] = DAT_007ca690;
        local_1c[1] = 0;
        local_14 = 0;

        uVar4 = st::fn_00401D84();
        local_1c[0] = STReplaceLowByte(st::storage_bit_cast<uint32_t>(static_cast<uint32_t>(local_1c[0])), (uint8_t)((char)uVar4));
        /* ST_CALLSITE[00572E26]: CALL dword ptr [0x0085bc64] */
        UVar4 = st::external_0000004E((LPCSTR)local_1c);
        if (UVar4 != 5) {
          uVar6 = 0xffffffff;
          pcVar9 = &CHAR_N_007ca694;
          do {
            pcVar11 = pcVar9;
            if (uVar6 == 0) break;
            uVar6 = uVar6 - 1;
            pcVar11 = pcVar9 + 1;
            cVar2 = *pcVar9;
            pcVar9 = pcVar11;
          } while (cVar2 != '\0');
          uVar6 = ~uVar6;
          pcVar9 = pcVar11 + -uVar6;
          pcVar11 = reinterpret_cast<char *>(local_1c);
          memmove(pcVar11, pcVar9, uVar6); /* compiler REP MOVS byte copy */
          uVar7 = 0;
        }
        st::fn_006B78C0(reinterpret_cast<char *>(local_1c),reinterpret_cast<char *>(local_1c));
        uVar6 = 0xffffffff;
        pcVar9 = reinterpret_cast<char *>(local_1c);
        do {
          pcVar11 = pcVar9;
          if (uVar6 == 0) break;
          uVar6 = uVar6 - 1;
          pcVar11 = pcVar9 + 1;
          cVar2 = *pcVar9;
          pcVar9 = pcVar11;
        } while (cVar2 != '\0');
        uVar6 = ~uVar6;
        pcVar9 = pcVar11 + -uVar6;
        pcVar11 = (char *)((int)this + 0x640);
        for (uVar7 = uVar6 >> 2; uVar7 != 0; uVar7 = uVar7 - 1) {
          *(undefined4 *)pcVar11 = *(undefined4 *)pcVar9;
          pcVar9 = pcVar9 + 4;
          pcVar11 = pcVar11 + 4;
        }
        for (uVar6 = uVar6 & 3; pcVar10 = reinterpret_cast<code *>(PTR_RegSetValueExA_0085b95c), uVar6 != 0; uVar6 = uVar6 - 1) {
          *pcVar11 = *pcVar9;
          pcVar9 = pcVar9 + 1;
          pcVar11 = pcVar11 + 1;
        }
      }
      /* ST_CALLSITE[00572EA5]: CALL ESI */
      (*pcVar10)(local_8,"CDAudioDrive",0,1,(int)this + 0x640,5);
      /* ST_CALLSITE[00572EBD]: CALL ESI */
      iVar5 = (*pcVar10)(local_8,"CharSet",0,4,(int)this + 0x781,4);
      if (iVar5 != 0) {
        /* ST_CALLSITE[00572EC7]: CALL dword ptr [0x0085b968] */
        st::external_000000C9(local_8);
        return 0;
      }
      /* ST_CALLSITE[00572EEE]: CALL ESI */
      iVar5 = (*pcVar10)(local_8,"Server",0,1,(int)this + 0xdae,0x40);
      if (iVar5 != 0) {
        /* ST_CALLSITE[00572EF8]: CALL dword ptr [0x0085b968] */
        st::external_000000C9(local_8);
        return 0;
      }
      if ((((uint)param_2 & 2) != 0) &&
         /* ST_CALLSITE[00572F26]: CALL ESI */
         (iVar5 = (*pcVar10)(local_8,"Editor",0,3,&DAT_008071f8,0x100), iVar5 != 0)) {
        /* ST_CALLSITE[00572F30]: CALL dword ptr [0x0085b968] */
        st::external_000000C9(local_8);
        return 0;
      }
      /* ST_CALLSITE[00572F45]: CALL dword ptr [0x0085b968] */
      st::external_000000C9(local_8);
      pcVar9 = (char *)((int)this + 0x28);
      st::fn_006B8280(pcVar9,pcVar9);
      local_c = (char *)((int)this + 300);
      st::fn_006B8280(local_c,local_c);
      local_10 = (char *)((int)this + 0x438);
      st::fn_006B8280(local_10,local_10);
      pcVar11 = (char *)((int)this + 0x230);
      st::fn_006B8280(pcVar11,pcVar11);
      pcVar1 = (char *)((int)this + 0x334);
      st::fn_006B8280(pcVar1,pcVar1);
      pcVar8 = (char *)((int)this + 0x53c);
      st::fn_006B8280(pcVar8,pcVar8);
      /* ST_CALLSITE[00572FB0]: CALL dword ptr [0x0085b960] */
      LVar3 = st::external_000000C7((HKEY)&DAT_80000002,st::pointer_boundary_cast<LPCSTR>("SOFTWARE\\Ellipse Studios\\Submarine Titans\\Directories"),reinterpret_cast<PHKEY>(&local_8)
                           );
      if (LVar3 == 0) {
        /* ST_CALLSITE[00572FD0]: CALL ESI */
        iVar5 = (*pcVar10)(local_8,"MainPath",0,1,pcVar9,0x104);
        if (iVar5 != 0) {
          /* ST_CALLSITE[00572FDA]: CALL dword ptr [0x0085b968] */
          st::external_000000C9(local_8);
          return 0;
        }
        /* ST_CALLSITE[00573001]: CALL ESI */
        iVar5 = (*pcVar10)(local_8,"SoundPath",0,1,pcVar11,0x104);
        if (iVar5 != 0) {
          /* ST_CALLSITE[0057300B]: CALL dword ptr [0x0085b968] */
          st::external_000000C9(local_8);
          return 0;
        }
        /* ST_CALLSITE[00573032]: CALL ESI */
        iVar5 = (*pcVar10)(local_8,"MusicPath",0,1,pcVar1,0x104);
        if (iVar5 != 0) {
          /* ST_CALLSITE[0057303C]: CALL dword ptr [0x0085b968] */
          st::external_000000C9(local_8);
          return 0;
        }
        /* ST_CALLSITE[00573063]: CALL ESI */
        iVar5 = (*pcVar10)(local_8,"VideoPath",0,1,local_c,0x104);
        if (iVar5 == 0) {
          /* ST_CALLSITE[00573094]: CALL ESI */
          iVar5 = (*pcVar10)(local_8,"DataPath",0,1,local_10,0x104);
          if (iVar5 != 0) {
            /* ST_CALLSITE[0057309E]: CALL dword ptr [0x0085b968] */
            st::external_000000C9(local_8);
            return 0;
          }
          /* ST_CALLSITE[005730C2]: CALL ESI */
          iVar5 = (*pcVar10)(local_8,"InstPath",0,1,pcVar8,0x104);
          if (iVar5 == 0) {
            /* ST_CALLSITE[005730E1]: CALL dword ptr [0x0085b968] */
            st::external_000000C9(local_8);
            return 1;
          }
          /* ST_CALLSITE[005730CC]: CALL dword ptr [0x0085b968] */
          st::external_000000C9(local_8);
          return 0;
        }
        /* ST_CALLSITE[0057306D]: CALL dword ptr [0x0085b968] */
        st::external_000000C9(local_8);
        return 0;
      }
    }
    else {
      /* ST_CALLSITE[005730F9]: CALL dword ptr [0x0085b968] */
      st::external_000000C9(local_8);
    }
  }
  return 0;
}

// 00573240 FUN_00573240
#line 1 "decomp/ST.exe/functions/00573240/decomp.c"

/* [STReturnSemanticsApplier] leaf_void.
   Evidence: leaf function has RET and never writes EAX/AX/AL/AH */

void __stdcall st::fn_00573240(void)

{
  return;
}

// 005734C0 FUN_005734c0
#line 4 "decomp/ST.exe/functions/005734C0/decomp.c"
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* [STPrototypeRepairApplier] Propagated parameter 1.
   Evidence: 005734C0 -> EXTERNAL:000000C4 @ 00573652

   [STPrototypeRepairApplier] Propagated parameter 2.
   Evidence: 005734C0 -> EXTERNAL:000000C5 @ 00573628

   [STReturnSemanticsApplier] ignored_eax_void.
   Evidence: all observed direct callers ignore the return register (ignored=2, used=0), and
   decompilation contains no value return */

void __thiscall st::fn_005734C0(void *this,LPDWORD lpcbData,PHKEY phkResult)

{
  char cVar1;
  uint uVar2;
  LSTATUS LVar3;
  int iVar4;
  uint uVar5;
  char *pcVar6;
  char *pcVar8;
  void *local_8;

  local_8 = this;
  if (((uint)phkResult & 1) != 0) {
    _DAT_008072f8 = 0;
    memset(&DAT_008072f8, 0, 0x82); /* compiler bulk-zero initialization */
    iVar4 = 0;
    _DAT_008072fc = 0x82;
    uVar2 = 0;
    do {
      _DAT_008072f8 = _DAT_008072f8 + (uint)(byte)(&DAT_008072f8)[uVar2];
      uVar2 = uVar2 + 1;
    } while (uVar2 < 0x82);
    STPiece<1,1>(DAT_00807300) = STPiece<1,1>(DAT_00807300) | 0xf;
    DAT_0080731a = 1;
    DAT_0080731e = 1;
    DAT_00807322 = 1;
    DAT_00807326 = 1;
    DAT_00807328 = 1;
    DAT_0080732c = 1;
    DAT_00807327 = 7;
    STPiece<0,1>(DAT_00807300) = 8;
    _DAT_00807330 = 3;
    DAT_00807332 = 1;
    _DAT_00807336 = 1;
    DAT_0080734c = 1;
    DAT_0080733a = 0;
    DAT_0080733b = 2;
    DAT_0080733c = 0;
    DAT_00807340 = 0;
    DAT_00807361 = 1;
    DAT_00807341 = 1;
    DAT_00807342 = 1;
    DAT_00807346 = 10;
    DAT_00807347 = 1;
    DAT_00807348 = 0;
    DAT_00807349 = 0;
    DAT_0080734d = 1;
    DAT_0080734e = 0;
    DAT_00807352 = 0;
    DAT_00807356 = 0;
    DAT_0080735a = 0;
    DAT_0080735e = 0;
    DAT_00807363 = 2;
    DAT_00807364 = 1;
    st::fn_00403760(static_cast<RecoveredRecordView_005739A0_CFCAF2B5 *>(this));
  }
  if (((uint)phkResult & 2) != 0) {
    memset(&DAT_008071f8, 0, 0x100); /* compiler bulk-zero initialization */
  }
  if (st::machine_word_boundary_cast<uint>(lpcbData) == st::machine_word_boundary_cast<uint>((LPDWORD)0x0)) goto LAB_005737e5;
  /* ST_CALLSITE[00573628]: CALL dword ptr [0x0085b958] */
  LVar3 = st::external_000000C5((HKEY)&DAT_80000001,st::pointer_boundary_cast<LPCSTR>("SOFTWARE\\Microsoft\\Windows\\CurrentVersion"),
                      (PHKEY)&phkResult);
  if (LVar3 == 0) {
    lpcbData = (LPDWORD)0x40;
    /* ST_CALLSITE[00573652]: CALL dword ptr [0x0085b954] */
    LVar3 = st::external_000000C4((HKEY)phkResult,st::pointer_boundary_cast<LPCSTR>("RegisteredOwner"),(LPDWORD)0x0,
                             (LPDWORD)&local_8,(LPBYTE)((int)this + 0x785),(LPDWORD)&lpcbData);
    /* ST_CALLSITE[00573662]: CALL dword ptr [0x0085b968] */
    st::external_000000C9((HKEY)phkResult);
    if (LVar3 != 0) goto LAB_0057366c;
  }
  else {
LAB_0057366c:
    uVar2 = 0xffffffff;
    pcVar6 = &CHAR_00h_008016a0;
    do {
      pcVar8 = pcVar6;
      if (uVar2 == 0) break;
      uVar2 = uVar2 - 1;
      pcVar8 = pcVar6 + 1;
      cVar1 = *pcVar6;
      pcVar6 = pcVar8;
    } while (cVar1 != '\0');
    uVar2 = ~uVar2;
    pcVar6 = pcVar8 + -uVar2;
    pcVar8 = (char *)((int)this + 0x785);
    memmove(pcVar8, pcVar6, uVar2); /* compiler REP MOVS byte copy */
    uVar5 = 0;
  }
  uVar2 = 0xffffffff;
  pcVar6 = &CHAR_N_007ca694;
  do {
    pcVar8 = pcVar6;
    if (uVar2 == 0) break;
    uVar2 = uVar2 - 1;
    pcVar8 = pcVar6 + 1;
    cVar1 = *pcVar6;
    pcVar6 = pcVar8;
  } while (cVar1 != '\0');
  uVar2 = ~uVar2;
  pcVar6 = pcVar8 + -uVar2;
  pcVar8 = (char *)((int)this + 0x640);
  memmove(pcVar8, pcVar6, uVar2); /* compiler REP MOVS byte copy */
  uVar5 = 0;
  uVar2 = 0xffffffff;
  STField<undefined4>(this,0x779) = 0xdeb00008;
  STField<undefined4>(this,0x77d) = 0;
  pcVar6 = &CHAR_N_007ca684;
  do {
    pcVar8 = pcVar6;
    if (uVar2 == 0) break;
    uVar2 = uVar2 - 1;
    pcVar8 = pcVar6 + 1;
    cVar1 = *pcVar6;
    pcVar6 = pcVar8;
  } while (cVar1 != '\0');
  uVar2 = ~uVar2;
  pcVar6 = pcVar8 + -uVar2;
  pcVar8 = (char *)((int)this + 0x749);
  memmove(pcVar8, pcVar6, uVar2); /* compiler REP MOVS byte copy */
  uVar5 = 0;
  uVar2 = 0xffffffff;
  pcVar6 = &CHAR_00h_008016a0;
  do {
    pcVar8 = pcVar6;
    if (uVar2 == 0) break;
    uVar2 = uVar2 - 1;
    pcVar8 = pcVar6 + 1;
    cVar1 = *pcVar6;
    pcVar6 = pcVar8;
  } while (cVar1 != '\0');
  uVar2 = ~uVar2;
  pcVar6 = pcVar8 + -uVar2;
  pcVar8 = (char *)((int)this + 0x28);
  memmove(pcVar8, pcVar6, uVar2); /* compiler REP MOVS byte copy */
  uVar5 = 0;
  uVar2 = 0xffffffff;
  pcVar6 = &CHAR_00h_008016a0;
  do {
    pcVar8 = pcVar6;
    if (uVar2 == 0) break;
    uVar2 = uVar2 - 1;
    pcVar8 = pcVar6 + 1;
    cVar1 = *pcVar6;
    pcVar6 = pcVar8;
  } while (cVar1 != '\0');
  uVar2 = ~uVar2;
  pcVar6 = pcVar8 + -uVar2;
  pcVar8 = (char *)((int)this + 300);
  memmove(pcVar8, pcVar6, uVar2); /* compiler REP MOVS byte copy */
  uVar5 = 0;
  uVar2 = 0xffffffff;
  pcVar6 = &CHAR_00h_008016a0;
  do {
    pcVar8 = pcVar6;
    if (uVar2 == 0) break;
    uVar2 = uVar2 - 1;
    pcVar8 = pcVar6 + 1;
    cVar1 = *pcVar6;
    pcVar6 = pcVar8;
  } while (cVar1 != '\0');
  uVar2 = ~uVar2;
  pcVar6 = pcVar8 + -uVar2;
  pcVar8 = (char *)((int)this + 0x438);
  memmove(pcVar8, pcVar6, uVar2); /* compiler REP MOVS byte copy */
  uVar5 = 0;
  uVar2 = 0xffffffff;
  pcVar6 = &CHAR_00h_008016a0;
  do {
    pcVar8 = pcVar6;
    if (uVar2 == 0) break;
    uVar2 = uVar2 - 1;
    pcVar8 = pcVar6 + 1;
    cVar1 = *pcVar6;
    pcVar6 = pcVar8;
  } while (cVar1 != '\0');
  uVar2 = ~uVar2;
  pcVar6 = pcVar8 + -uVar2;
  pcVar8 = (char *)((int)this + 0x230);
  memmove(pcVar8, pcVar6, uVar2); /* compiler REP MOVS byte copy */
  uVar5 = 0;
  uVar2 = 0xffffffff;
  pcVar6 = &CHAR_00h_008016a0;
  do {
    pcVar8 = pcVar6;
    if (uVar2 == 0) break;
    uVar2 = uVar2 - 1;
    pcVar8 = pcVar6 + 1;
    cVar1 = *pcVar6;
    pcVar6 = pcVar8;
  } while (cVar1 != '\0');
  uVar2 = ~uVar2;
  pcVar6 = pcVar8 + -uVar2;
  pcVar8 = (char *)((int)this + 0x334);
  memmove(pcVar8, pcVar6, uVar2); /* compiler REP MOVS byte copy */
  uVar5 = 0;
  uVar2 = 0xffffffff;
  pcVar6 = &CHAR_00h_008016a0;
  do {
    pcVar8 = pcVar6;
    if (uVar2 == 0) break;
    uVar2 = uVar2 - 1;
    pcVar8 = pcVar6 + 1;
    cVar1 = *pcVar6;
    pcVar6 = pcVar8;
  } while (cVar1 != '\0');
  uVar2 = ~uVar2;
  pcVar6 = pcVar8 + -uVar2;
  pcVar8 = (char *)((int)this + 0x645);
  memmove(pcVar8, pcVar6, uVar2); /* compiler REP MOVS byte copy */
LAB_005737e5:
  st::fn_004026A8(static_cast<RecoveredReceiver_00573260 *>(this));
  return;
}

// 005738D0 FUN_005738d0
#line 4 "decomp/ST.exe/functions/005738D0/decomp.c"
undefined4 __fastcall st::fn_005738D0(AnonShape_005738D0_F693E267 *param_1)

{
  int iVar1;
  CHAR local_108 [260];

  st::fn_00404769(param_1,(LPDWORD)0x0,(PHKEY)0x1);
  st::fn_004026A8
            (reinterpret_cast<RecoveredReceiver_00573260 *>(param_1));
  /* ST_CALLSITE[0057390A]: CALL dword ptr [0x0085bde8] */
  st::external_00000080(reinterpret_cast<LPSTR>(local_108),st::mutable_c_string("%s%s%s"),&param_1->field_0x28,st_global_0079B0CC,
            &param_1->field_0x785);
  /* ST_CALLSITE[0057391C]: CALL dword ptr [0x0085bc7c] */
  st::external_00000054(reinterpret_cast<LPCSTR>(local_108),(LPSECURITY_ATTRIBUTES)0x0);
  iVar1 = st::fn_004042B9(param_1,1);
  if (iVar1 != 0) {
    iVar1 = st::fn_004046B0((int)param_1);
    if (iVar1 != 0) {
      param_1->field_0DEE = 1;
      return 1;
    }
  }
  param_1->field_0DEE = 0;
  return 0;
}

// 005739A0 FUN_005739a0
#line 4 "decomp/ST.exe/functions/005739A0/decomp.c"
void __fastcall st::fn_005739A0(RecoveredRecordView_005739A0_CFCAF2B5 *param_1)

{
  int iVar1;

  memset(&param_1->field_080E, 0, 0x190); /* compiler bulk-zero initialization */
  iVar1 = 0;
  memset(&param_1->field_0D86, 0, 0x28); /* compiler bulk-zero initialization */
  iVar1 = 0;
  param_1->field_099E = 0x4e;
  param_1->field_0ADE = 0xa206;
  param_1->field_09A2 = 0x4a;
  param_1->field_0AE2 = 0xa207;
  param_1->field_09A6 = 0x37;
  param_1->field_0AE6 = 0xa209;
  param_1->field_09AA = 0xb5;
  param_1->field_0AEA = 0xa208;
  param_1->field_09AE = 200;
  param_1->field_0AEE = 0xa12f;
  param_1->field_09B2 = 0xd0;
  param_1->field_0AF2 = 0xa130;
  param_1->field_09B6 = 0xcd;
  param_1->field_0AF6 = 0xa131;
  param_1->field_09BA = 0xcb;
  param_1->field_0AFA = 0xa132;
  param_1->field_09BE = 1;
  param_1->field_0AFE = 0xa101;
  param_1->field_09C2 = 0x8000018;
  param_1->field_0B02 = 0xa102;
  param_1->field_09C6 = 0x1c;
  param_1->field_0B06 = 0xa124;
  param_1->field_09CA = 0x8000039;
  param_1->field_0B0A = 0xa122;
  param_1->field_09CE = 0xf;
  param_1->field_0B0E = 0xa123;
  param_1->field_09D2 = 0x800001f;
  param_1->field_0B12 = 0xa11f;
  param_1->field_09D6 = 0x8000026;
  param_1->field_0B16 = 0xa120;
  param_1->field_09DA = 0x15;
  param_1->field_0B1A = 0xa105;
  param_1->field_09DE = 0x31;
  param_1->field_0B1E = 0xa106;
  param_1->field_09E2 = 0x4800002e;
  param_1->field_0B22 = 0xa0ff;
  param_1->field_09E6 = 0x4000002d;
  param_1->field_0B26 = 0xa103;
  param_1->field_09EA = 0x40000010;
  param_1->field_0B2A = 0xa104;
  param_1->field_09EE = 0x4f;
  param_1->field_0B2E = 0xa1ff;
  param_1->field_09F2 = 0x50;
  param_1->field_0B32 = 0xa200;
  param_1->field_09F6 = 0x51;
  param_1->field_0B36 = 0xa201;
  param_1->field_09FA = 0x4b;
  param_1->field_0B3A = 0xa202;
  param_1->field_09FE = 0x4c;
  param_1->field_0B3E = 0xa203;
  param_1->field_0A02 = 0x52;
  param_1->field_0B42 = 0xa204;
  param_1->field_0A06 = 0x53;
  param_1->field_0B46 = 0xa205;
  param_1->field_0A0A = 0x8000002;
  param_1->field_0B4A = 0xa313;
  param_1->field_0A0E = 0x8000003;
  param_1->field_0B4E = 0xa314;
  param_1->field_0A12 = 0x8000004;
  param_1->field_0B52 = 0xa315;
  param_1->field_0A16 = 0x8000005;
  param_1->field_0B56 = 0xa316;
  param_1->field_0A1A = 0x8000006;
  param_1->field_0B5A = 0xa317;
  param_1->field_0A1E = 0x8000007;
  param_1->field_0B5E = 0xa318;
  param_1->field_0A22 = 0x8000008;
  param_1->field_0B62 = 0xa319;
  param_1->field_0A26 = 0x8000009;
  param_1->field_0B66 = 0xa31a;
  param_1->field_0A2A = 0x800000a;
  param_1->field_0B6A = 0xa31b;
  param_1->field_0A2E = 0x800000b;
  param_1->field_0B6E = 0xa31c;
  param_1->field_0A32 = 2;
  param_1->field_0B72 = 0xa31d;
  param_1->field_0A36 = 3;
  param_1->field_0B76 = 0xa31e;
  param_1->field_0A3A = 4;
  param_1->field_0B7A = 0xa31f;
  param_1->field_0A3E = 5;
  param_1->field_0B7E = 0xa320;
  param_1->field_0A42 = 6;
  param_1->field_0B82 = 0xa321;
  param_1->field_0A46 = 7;
  param_1->field_0B86 = 0xa322;
  param_1->field_0A4A = 8;
  param_1->field_0B8A = 0xa323;
  param_1->field_0A4E = 9;
  param_1->field_0B8E = 0xa324;
  param_1->field_0A52 = 10;
  param_1->field_0B92 = 0xa325;
  param_1->field_0A56 = 0xb;
  param_1->field_0B96 = 0xa326;
  param_1->field_0A5A = 0x100003b;
  param_1->field_0B9A = 0xa2ff;
  param_1->field_0A5E = 0x100003c;
  param_1->field_0B9E = 0xa300;
  param_1->field_0A62 = 0x100003d;
  param_1->field_0BA2 = 0xa301;
  param_1->field_0A66 = 0x100003e;
  param_1->field_0BA6 = 0xa302;
  param_1->field_0A6A = 0x100003f;
  param_1->field_0BAA = 0xa303;
  param_1->field_0A6E = 0x1000040;
  param_1->field_0BAE = 0xa304;
  param_1->field_0A72 = 0x1000041;
  param_1->field_0BB2 = 0xa305;
  param_1->field_0A76 = 0x1000042;
  param_1->field_0BB6 = 0xa306;
  param_1->field_0A7A = 0x1000043;
  param_1->field_0BBA = 0xa307;
  param_1->field_0A7E = 0x1000044;
  param_1->field_0BBE = 0xa308;
  param_1->field_0A82 = 0x3b;
  param_1->field_0BC2 = 0xa309;
  param_1->field_0A86 = 0x3c;
  param_1->field_0BC6 = 0xa30a;
  param_1->field_0A8A = 0x3d;
  param_1->field_0BCA = 0xa30b;
  param_1->field_0A8E = 0x3e;
  param_1->field_0BCE = 0xa30c;
  param_1->field_0A92 = 0x3f;
  param_1->field_0BD2 = 0xa30d;
  param_1->field_0A96 = 0x40;
  param_1->field_0BD6 = 0xa30e;
  param_1->field_0A9A = 0x41;
  param_1->field_0BDA = 0xa30f;
  param_1->field_0A9E = 0x42;
  param_1->field_0BDE = 0xa310;
  param_1->field_0AA2 = 0x43;
  param_1->field_0BE2 = 0xa311;
  param_1->field_0AA6 = 0x44;
  param_1->field_0BE6 = 0xa312;
  param_1->field_0AAA = 0x58;
  param_1->field_0BEA = 0xa32f;
  param_1->field_0AAE = 0x57;
  param_1->field_0BEE = 0xa330;
  param_1->field_0AB2 = 0x4000001c;
  param_1->field_0BF2 = 0xa126;
  param_1->field_0AB6 = 0x800001c;
  param_1->field_0BF6 = 0xa127;
  param_1->field_0ABA = 0x100001c;
  param_1->field_0BFA = 0xa125;
  param_1->field_0ABE = 0x39;
  param_1->field_0BFE = 0xa128;
  memset(&param_1->field_0C1E, 0, 0x168); /* compiler bulk-zero initialization */
  param_1->field_0C1E = 0x1000000;
  param_1->field_0C96 = 0xa4ff;
  param_1->field_0D0E = 0xa500;
  param_1->field_0C22 = 0xfe;
  param_1->field_0C9A = 0xa501;
  param_1->field_0D12 = 0xa502;
  param_1->field_0C26 = 0xfd;
  param_1->field_0D16 = 0xa503;
  param_1->field_0C2A = 0xfe;
  param_1->field_0CA2 = 0xa504;
  param_1->field_0D1A = 0xa505;
  param_1->field_0C2E = 0x10000fe;
  param_1->field_0CA6 = 0xa506;
  param_1->field_0D1E = 0xa507;
  param_1->field_0C32 = 0x4800001e;
  param_1->field_0CAA = 0xa508;
  param_1->field_0C36 = 0x48000032;
  param_1->field_0CAE = 0xa509;
  param_1->field_0C3A = 0x4800001f;
  param_1->field_0CB2 = 0xa50a;
  param_1->field_0C3E = 0x48000014;
  param_1->field_0CB6 = 0xa50b;
  param_1->field_0C42 = 0x48000030;
  param_1->field_0CBA = 0xa50c;
  param_1->field_0C46 = 0xfd;
  param_1->field_0D36 = 0xa50d;
  param_1->field_0C4A = 0x1000020;
  param_1->field_0D3A = 0xa50e;
  param_1->field_0C4E = 0xfd;
  param_1->field_0D3E = 0xa50f;
  param_1->field_0C52 = 0xfe;
  param_1->field_0D42 = 0xa510;
  param_1->field_0C56 = 0x10000fe;
  param_1->field_0D46 = 0xa511;
  param_1->field_0C5A = 0x400000fe;
  param_1->field_0D4A = 0xa512;
  param_1->field_0C5E = 0x10000fd;
  param_1->field_0D4E = 0xa513;
  param_1->field_0C62 = 0xfd;
  param_1->field_0D52 = 0xa514;
  param_1->field_0C66 = 0xfe;
  param_1->field_0D56 = 0xa515;
  param_1->field_0C6A = 0xfc;
  param_1->field_0CE2 = 0xa516;
  param_1->field_0C6E = 0xfe;
  param_1->field_0CE6 = 0xa517;
  param_1->field_0D5E = 0xa518;
  param_1->field_0C72 = 0xfd;
  param_1->field_0D62 = 0xa519;
  param_1->field_0C76 = 0x48000013;
  param_1->field_0CEE = 0xa51a;
  param_1->field_080E = 0x32;
  param_1->field_0812 = 0x1e;
  param_1->field_0816 = 0x1f;
  param_1->field_081A = 0x13;
  param_1->field_081E = 0x4000001e;
  param_1->field_0822 = 0x8000022;
  param_1->field_0826 = 0x8000019;
  param_1->field_082A = 0x800001e;
  param_1->field_082E = 0x800002c;
  param_1->field_0832 = 0x800001f;
  param_1->field_0836 = 0x4000002e;
  param_1->field_083A = 0x40000012;
  param_1->field_083E = 0x40000020;
  param_1->field_0842 = 0x40000019;
  param_1->field_0846 = 0x40000022;
  param_1->field_084A = 0x30;
  param_1->field_0852 = 0x26;
  param_1->field_0856 = 0x16;
  param_1->field_085A = 0x40000013;
  param_1->field_085E = 0x18;
  param_1->field_0862 = 0x13;
  param_1->field_0866 = 0x30;
  param_1->field_0882 = 0x1a;
  param_1->field_0886 = 0x1b;
  param_1->field_0892 = 0x14;
  param_1->field_08B6 = 0x2f;
  param_1->field_0D86 = 0x4900003b;
  param_1->field_0D8A = 0x4900003c;
  param_1->field_0D8E = 0x4900003d;
  param_1->field_0D92 = 0x4900003e;
  param_1->field_0D96 = 0x4900003f;
  param_1->field_0D9A = 0x49000040;
  param_1->field_0D9E = 0x49000041;
  param_1->field_0DA2 = 0x49000042;
  param_1->field_0DA6 = 0x49000043;
  param_1->field_0DAA = 0x49000044;
  return;
}

// 00574540 FUN_00574540
#line 1 "decomp/ST.exe/functions/00574540/decomp.c"

/* [STUnclaimedCodeApplier] Exact function entry recovered from thunk_target.
   Evidence: D:007A4108>00574520 | P:007A4108>00574520 */

void st::fn_00574540(void)

{
  PTR_008073cc = PTR_008032c0;
  return;
}

// 00574580 FUN_00574580
#line 1 "decomp/ST.exe/functions/00574580/decomp.c"

/* [STUnclaimedCodeApplier] Exact function entry recovered from thunk_target.
   Evidence: D:007A410C>00574560 | P:007A410C>00574560 */

void st::fn_00574580(void)

{
  PTR_00807560 = PTR_008032c4;
  return;
}

// 005745C0 FUN_005745c0
#line 1 "decomp/ST.exe/functions/005745C0/decomp.c"

/* [STUnclaimedCodeApplier] Exact function entry recovered from thunk_target.
   Evidence: D:007A4110>005745A0 | P:007A4110>005745A0 */

void st::fn_005745C0(void)

{
  PTR_008073c8 = PTR_008032bc;
  return;
}

// 005745E0 FUN_005745e0
#line 4 "decomp/ST.exe/functions/005745E0/decomp.c"
/* [STReturnSemanticsApplier] ignored_eax_void.
   Evidence: all observed direct callers ignore the return register (ignored=2, used=0, unknown=0),
   and decompilation contains no value return */

void __cdecl st::fn_005745E0(RecoveredRecordView_005745E0_17311247 *param_1,undefined4 *param_2)

{
  RecursiveNode_ST3DSMAPContext_0140_DDDC9F89 **ppRVar1;
  ushort uVar2;
  AnonNested_AnonShape_005745E0_AF52CC75_044D_E2486BFB *pAVar3;
  ST3DSMAPContext *pSVar4;
  byte bVar5;
  int *piVar6;
  int iVar7;
  uint uVar8;
  uint uVar9;
  uint uVar10;
  char *pcVar11;
  byte *pbVar12;
  uint local_28;
  void *local_24;
  int local_20;
  void *local_18;
  int local_14;
  int local_10;
  int local_c;
  int local_8;

  if (((*(short *)(param_2 + 2) != 0) &&
      (uVar2 = STField<ushort>(param_2,0x4e), (uVar2 & 0x4000) == 0)) &&
     (((uVar2 & 0x2000) == 0 || ((uVar2 & 0x1000) == 0)))) {
    param_1->field_044D->field_0004 = 0;
    do {
      pAVar3 = param_1->field_044D;
      uVar8 = pAVar3->field_0004;
      if ((uint)pAVar3->field_000C <= uVar8) goto cf_break_loop_00574651;
      piVar6 = (int *)(*(int *)&pAVar3->field_0x8 * uVar8 + pAVar3[1].field_000C);
      pAVar3->field_0004 = uVar8 + 1;
      if (piVar6 == nullptr) goto cf_break_loop_00574651;
    } while (param_2[10] != *piVar6);
    if (piVar6 == nullptr) {
cf_break_loop_00574651:
      local_14 = (int)STField<short>(param_2,6);
      local_18 = (void *)(int)*(short *)(param_2 + 1);
      local_10 = (int)*(short *)(param_2 + 2);
      *(undefined2 *)(param_2 + 1) = 0;
      STField<undefined2>(param_2,6) = 0;
      *(undefined2 *)(param_2 + 2) = 0;
      pSVar4 = g_sT3DSMAPContext_0080760C;
      ppRVar1 = &g_sT3DSMAPContext_0080760C->field_0140;
      *param_2 = st::machine_word_boundary_cast<undefined4>(g_sT3DSMAPContext_0080760C->field_0140);
      *ppRVar1 = reinterpret_cast<RecursiveNode_ST3DSMAPContext_0140_DDDC9F89 *>(param_2);
      pSVar4->field_013C = pSVar4->field_013C + 1;
      st::fn_006DDBE0(g_sT3DSMAPContext_0080760C);
      g_sT3DSMAPContext_0080760C->field_0124 = 3;
      st::fn_006DDD50(g_sT3DSMAPContext_0080760C);
      g_sT3DSMAPContext_0080760C->field_0124 = 4;
      st::fn_006DDD50(g_sT3DSMAPContext_0080760C);
      pSVar4 = g_sT3DSMAPContext_0080760C;
      g_sT3DSMAPContext_0080760C->field_0140 = nullptr;
      pSVar4->field_013C = 0;
      *(undefined2 *)(param_2 + 1) = STPiece<0,2>(local_18);
      STField<undefined2>(param_2,6) = (undefined2)local_14;
      *(undefined2 *)(param_2 + 2) = (undefined2)local_10;

      local_24 = st::fn_006AAC10
                           ((uint)param_1->field_0004 * (uint)param_1->field_0004);
      local_28 = param_2[10];
      local_10 = 0;
      local_c = 0;
      while( true ) {
        do {
          local_14 = 0;
          uVar8 = (uint)param_1->field_0004;
          local_8 = 0;
          if (uVar8 != 0) {
            do {
              iVar7 = uVar8 * local_10 + local_8;
              local_20 = uVar8 * local_c;
              uVar10 = 0;
              if (uVar8 != 0) {
                pcVar11 = (char *)(g_sT3DSMAPContext_0080760C->field_0028 * iVar7 +
                                   g_sT3DSMAPContext_0080760C->field_000C + local_20);
                do {
                  if (*pcVar11 != '\0') {
                    if (*pcVar11 == -1) {
                      local_14 = local_14 + 1;
                      uVar9 = uVar10 & 0x80000003;
                      if ((int)uVar9 < 0) {
                        uVar9 = (uVar9 - 1 | 0xfffffffc) + 1;
                      }
                      bVar5 = (&DAT_007ca6a4)[uVar9];
                    }
                    else {
                      uVar9 = uVar10 & 0x80000003;
                      if ((int)uVar9 < 0) {
                        uVar9 = (uVar9 - 1 | 0xfffffffc) + 1;
                      }
                      bVar5 = STField<byte>(uVar9,0x7CA6A8);
                    }
                    pbVar12 = (byte *)((int)local_24 +
                                      (STSignedDiv4(uVar10)) +
                                      (STSignedDiv4(local_20)) +
                                      st::storage_bit_cast<int>(static_cast<uint32_t>(uVar8 * iVar7)) / 2);
                    *pbVar12 = *pbVar12 | bVar5;
                  }
                  uVar10 = uVar10 + 1;
                  pcVar11 = pcVar11 + 1;
                } while ((int)uVar10 < (int)(uint)param_1->field_0004);
              }
              local_8 = local_8 + 1;
              uVar8 = (uint)param_1->field_0004;
            } while (local_8 < (int)uVar8);
          }
          local_c = local_c + 1;
        } while (local_c < 2);
        local_10 = local_10 + 1;
        if (1 < local_10) break;
        local_c = 0;
      }
      local_18 = local_24;

      st::fn_006AE1C0(reinterpret_cast<DArrayTy *>(param_1->field_044D),&local_28);
      param_2[6] = st::machine_word_boundary_cast<undefined4>(local_18);
      return;
    }
    param_2[6] = piVar6[1];
  }
  return;
}

// 00574920 FUN_00574920
#line 4 "decomp/ST.exe/functions/00574920/decomp.c"
/* [STReturnSemanticsApplier] ignored_eax_void.
   Evidence: all observed direct callers ignore the return register (ignored=2, used=0, unknown=0),
   and decompilation contains no value return */

void __cdecl
st::fn_00574920(RecoveredRecordView_00574920_F0A9E3AD *param_1,int param_2,int param_3,
            undefined4 *param_4)

{
  alignas(4) byte st_stack_frame[184];

  byte bVar1;
  DArrayTy *pDVar2;
  int iVar3;
  byte *puVar4;
  void *pvVar5;
  byte *puVar6;
  uint *puVar7;
  int iVar8;
  uint uVar9;
  uint uVar10;
  int iVar11;
  int *piVar12;
  uint local_6c;
  uint local_68;
  uint local_64;
  byte *local_60;
  uint local_5c;
  int local_58;
  int local_50;
  undefined4 *local_4c;
  int local_48;
  byte *local_44;
  int local_40;
  int local_3c;
  int local_34;
  uint local_30;
  int *local_2c;
  int local_28;
  int local_24;
  int local_20;
  byte *local_1c;
  void *local_14;
  byte *puStack_10;
  undefined *puStack_c;
  uint local_8;
  local_8 = 0xffffffff;
  puStack_c = (undefined *)&DAT_0079b0f8;
  puStack_10 = (byte *)&st_image_0072D964;
  local_14 = ExceptionList;
  local_1c = (st_stack_frame + 8);
  local_4c = nullptr;
  iVar3 = (int)param_1->field_0002 * (int)param_1->field_0000;
  local_24 = STSignedDiv4(iVar3);
  local_40 = 1;
  local_2c = reinterpret_cast<int *>((&param_1[1].field_0x4 +
                    (local_24 * 5 + param_2 + (param_1->field_0000 * param_3) / 2) * 4));
  local_34 = 5;
  ExceptionList = &local_14;
  do {
    if (local_34 < 0) {
      ExceptionList = local_14;
      return;
    }
    iVar3 = *local_2c;
    if (iVar3 != 0) {
      local_20 = 0;
      local_3c = 0;
      local_28 = 0;
      local_58 = iVar3;
      if ((STField<int>(iVar3,0x10) != 0) && (STField<int>(iVar3,0x14) != 0)) {
        param_1->field_0451->iteratorIndex = 0;
        do {
          pDVar2 = param_1->field_0451;
          uVar10 = pDVar2->iteratorIndex;
          if (uVar10 < pDVar2->count) {
            piVar12 = DArrayAt<int>(pDVar2, uVar10);
            pDVar2->iteratorIndex = uVar10 + 1;
          }
          else {
            piVar12 = nullptr;
          }
        } while ((piVar12 != nullptr) &&
                ((STField<int>(iVar3,0x10) != *piVar12 || (STField<int>(iVar3,0x14) != piVar12[1]))));
        local_3c = 1;
        if (piVar12 == nullptr) {
          st::fn_006A5E90(*(short **)(iVar3 + 0xc));

          puVar4 = (byte *)st::fn_006AAC70
                             ((uint)(byte)param_1->field_0x4 * (uint)(byte)param_1->field_0x4 * 4);
          *(undefined4 **)(iVar3 + 0xc) = reinterpret_cast<undefined4 *>(puVar4);
          local_28 = 1;
          local_20 = 1;
          if (*(undefined4 **)(iVar3 + 0x10) != nullptr) {
            puVar6 = reinterpret_cast<byte *>((*(undefined4 **)(iVar3 + 0x10)));
            for (iVar8 = (uint)(byte)param_1->field_0x4 * (uint)(byte)param_1->field_0x4; iVar8 != 0
                ; iVar8 = iVar8 + -1) {
              *puVar4 = *puVar6;
              puVar6 = reinterpret_cast<byte *>((puVar6 + 1));
              puVar4 = reinterpret_cast<byte *>((puVar4 + 1));
            }
            for (iVar8 = 0; iVar8 != 0; iVar8 = iVar8 + -1) {
              *(undefined1 *)puVar4 = *(undefined1 *)puVar6;
              puVar6 = (byte *)((int)puVar6 + 1);
              puVar4 = (byte *)((int)puVar4 + 1);
            }
          }
          local_8 = 0;
          iVar8 = (uint)(byte)param_1->field_0x4 << 1;
          st::fn_006B03D0(*(char **)(iVar3 + 0xc),*(char **)(iVar3 + 0x14),iVar8,iVar8,
                       STField<char>(iVar3,0xA));
          local_8 = 0xffffffff;
        }
        else {
          if (*(short **)(iVar3 + 0xc) != nullptr) {
            param_1->field_0451->iteratorIndex = 0;
            do {
              pDVar2 = param_1->field_0451;
              uVar10 = pDVar2->iteratorIndex;
              if (uVar10 < pDVar2->count) {
                piVar12 = DArrayAt<int>(pDVar2, uVar10);
                pDVar2->iteratorIndex = uVar10 + 1;
              }
              else {
                piVar12 = nullptr;
              }
              if (piVar12 == nullptr) goto LAB_00574b14;
            } while (STField<int>(iVar3,0xC) != piVar12[2]);
            if (piVar12 == nullptr) {
LAB_00574b14:
              st::fn_006A5E90(*(short **)(iVar3 + 0xc));
            }
          }
          STField<int>(iVar3,0xC) = piVar12[2];
        }
      }
      if ((local_34 == 0) || ((STField<byte>(iVar3,0x4F) & 0x10) != 0)) {
        if (local_40 == 0) goto LAB_00574b4a;
      }
      else {
        local_4c = *(undefined4 **)(iVar3 + 0x18);
        if (local_4c != nullptr) {
LAB_00574b4a:
          if (local_40 == 0) {
            if (local_3c == 0) {
              if (STField<int>(iVar3,0xC) != 0) {
                param_1->field_0451->iteratorIndex = 0;
                do {
                  pDVar2 = param_1->field_0451;
                  uVar10 = pDVar2->iteratorIndex;
                  if (uVar10 < pDVar2->count) {
                    pvVar5 = DArrayAt<void>(pDVar2, uVar10);
                    pDVar2->iteratorIndex = uVar10 + 1;
                  }
                  else {
                    pvVar5 = nullptr;
                  }
                  if (pvVar5 == nullptr) goto LAB_00574bcc;
                } while (STField<int>(iVar3,0xC) != STField<int>(pvVar5,8));
                if (pvVar5 == nullptr) {
LAB_00574bcc:
                  st::fn_006A5E90(*(short **)(iVar3 + 0xc));
                }
              }

              puVar6 = (byte *)st::fn_006AAC70
                                 ((uint)(byte)param_1->field_0x4 * (uint)(byte)param_1->field_0x4 *
                                  4);
              *(undefined4 **)(iVar3 + 0xc) = reinterpret_cast<undefined4 *>(puVar6);
              puVar4 = reinterpret_cast<byte *>((*(undefined4 **)(iVar3 + 0x10)));
              if ((puVar4 != nullptr) ||
                 (puVar4 = reinterpret_cast<byte *>(*(undefined4 **)(iVar3 + 0x14)), puVar4 != nullptr)) {
                for (iVar8 = (uint)(byte)param_1->field_0x4 * (uint)(byte)param_1->field_0x4;
                    iVar8 != 0; iVar8 = iVar8 + -1) {
                  *puVar6 = *puVar4;
                  puVar4 = reinterpret_cast<byte *>((puVar4 + 1));
                  puVar6 = reinterpret_cast<byte *>((puVar6 + 1));
                }
                for (iVar8 = 0; iVar8 != 0; iVar8 = iVar8 + -1) {
                  *(undefined1 *)puVar6 = *(undefined1 *)puVar4;
                  puVar4 = (byte *)((int)puVar4 + 1);
                  puVar6 = (byte *)((int)puVar6 + 1);
                }
              }
            }
            else if (local_20 == 0) {

              puVar7 = static_cast<uint *>(st::fn_006AAC70
                                 ((uint)(byte)param_1->field_0x4 * (uint)(byte)param_1->field_0x4 *
                                  4));
              puVar4 = reinterpret_cast<byte *>((*(undefined4 **)(iVar3 + 0xc)));
              puVar6 = reinterpret_cast<byte *>((puVar7));
              for (iVar8 = (uint)(byte)param_1->field_0x4 * (uint)(byte)param_1->field_0x4;
                  iVar8 != 0; iVar8 = iVar8 + -1) {
                *puVar6 = *puVar4;
                puVar4 = reinterpret_cast<byte *>((puVar4 + 1));
                puVar6 = reinterpret_cast<byte *>((puVar6 + 1));
              }
              for (iVar8 = 0; iVar8 != 0; iVar8 = iVar8 + -1) {
                *(undefined1 *)puVar6 = *(undefined1 *)puVar4;
                puVar4 = (byte *)((int)puVar4 + 1);
                puVar6 = (byte *)((int)puVar6 + 1);
              }
              *(undefined4 **)(iVar3 + 0xc) = puVar7;
            }
            local_28 = 0;
            if ((local_34 == 0) || ((STField<byte>(iVar3,0x4F) & 0x10) != 0)) {
              for (local_50 = 0; local_50 < st::storage_bit_cast<int>(static_cast<uint32_t>((uint)(byte)param_1->field_0x4 * 2));
                  local_50 = local_50 + 1) {
                iVar8 = (uint)(byte)param_1->field_0x4 * local_50;
                local_48 = iVar8 / 2 + (int)param_4;
                local_60 = (byte *)(STField<int>(iVar3,0xC) + iVar8 * 2);
                local_30 = 0;
                while ((int)local_30 < st::storage_bit_cast<int>(static_cast<uint32_t>((uint)(byte)param_1->field_0x4 * 2))) {
                  uVar10 = local_30 & 0x80000003;
                  if ((int)uVar10 < 0) {
                    uVar10 = (uVar10 - 1 | 0xfffffffc) + 1;
                  }
                  local_5c = st::storage_bit_cast<uint>(static_cast<uint32_t>(*(byte *)((STSignedDiv4(local_30))
                                             + local_48) & (&DAT_007ca6a4)[uVar10]));
                  if (local_5c == 0) {
LAB_00574e10:
                    local_30 = local_30 + 1;
                    local_60 = local_60 + 1;
                  }
                  else {
                    if (local_5c != (byte)(&DAT_007ca6a4)[uVar10]) {
                      *local_60 = *(byte *)((uint)*local_60 + (int)PTR_008073c8);
                      goto LAB_00574e10;
                    }
                    *local_60 = *(byte *)((uint)*local_60 + (int)PTR_00807560);
                    local_30 = local_30 + 1;
                    local_60 = local_60 + 1;
                  }
                }
              }
            }
            else {
              for (local_50 = 0; local_50 < st::storage_bit_cast<int>(static_cast<uint32_t>((uint)(byte)param_1->field_0x4 * 2));
                  local_50 = local_50 + 1) {
                iVar11 = (uint)(byte)param_1->field_0x4 * local_50;
                iVar8 = iVar11 / 2;
                local_48 = iVar8 + (int)param_4;
                local_44 = (undefined1 *)(iVar8 + (int)local_4c);
                local_60 = (byte *)(STField<int>(iVar3,0xC) + iVar11 * 2);
                for (local_30 = 0; (int)local_30 < st::storage_bit_cast<int>(static_cast<uint32_t>((uint)(byte)param_1->field_0x4 * 2));
                    local_30 = local_30 + 1) {
                  iVar3 = STSignedDiv4(local_30);
                  uVar10 = local_30 & 0x80000003;
                  if ((int)uVar10 < 0) {
                    uVar10 = (uVar10 - 1 | 0xfffffffc) + 1;
                  }
                  bVar1 = (&DAT_007ca6a4)[uVar10];
                  if ((bVar1 & local_44[iVar3]) == bVar1) {
                    local_5c = st::storage_bit_cast<uint>(static_cast<uint32_t>(*(byte *)(iVar3 + local_48) & bVar1));
                    if (local_5c != 0) {
                      if (local_5c == bVar1) {
                        *local_60 = *(byte *)((uint)*local_60 + (int)PTR_00807560);
                      }
                      else {
                        *local_60 = *(byte *)((uint)*local_60 + (int)PTR_008073c8);
                      }
                    }
                  }
                  *(byte *)(iVar3 + local_48) =
                       *(byte *)(iVar3 + local_48) | (&DAT_007ca6a4)[uVar10] & local_44[iVar3];
                  local_60 = local_60 + 1;
                  iVar3 = local_58;
                }
              }
            }
            local_8 = 0xffffffff;
          }
          else {
            uVar9 = (uint)(byte)param_1->field_0x4 * (uint)(byte)param_1->field_0x4;
            puVar4 = reinterpret_cast<byte *>((local_4c));
            puVar6 = reinterpret_cast<byte *>((param_4));
            memmove(puVar6, puVar4, uVar9); /* compiler REP MOVS byte copy */
            local_40 = 0;
          }
        }
      }
      if (local_28 != 0) {
        local_6c = STField<undefined4>(iVar3,0x10);
        local_68 = STField<undefined4>(iVar3,0x14);
        local_64 = STField<undefined4>(iVar3,0xC);

        st::fn_006AE1C0(param_1->field_0451,&local_6c);
      }
    }
    local_34 = local_34 + -1;
    local_2c = local_2c + -local_24;
  } while( true );
}

// 00575030 FUN_00575030
#line 4 "decomp/ST.exe/functions/00575030/decomp.c"
void __cdecl st::fn_00575030(RecoveredRecord_00575030_3480E3A1 *param_1,int param_2,int param_3)

{
  int param_3_after_write;

  AnonNested_RecoveredRecord_00575030_3480E3A1_0451_D5C45A4B *pAVar1;
  uint uVar2;
  RecoveredRecord_00575030_3480E3A1 *pRVar3;
  int iVar4;
  int iVar5;
  int iVar6;

  pRVar3 = param_1;
  iVar4 = (int)param_1->field_0002 * (int)*(short *)param_1;
  iVar5 = *(short *)param_1 * param_3;
  iVar4 = STSignedDiv4(iVar4);
  param_3_after_write = 6; /* compiler stack-slot lifetime split */
  param_1 = reinterpret_cast<RecoveredRecord_00575030_3480E3A1 *>((&param_1[1].field_0x4 + (iVar4 * 5 + param_2 + iVar5 / 2) * 4));
  do {
    iVar5 = *(int *)param_1;
    if ((iVar5 != 0) && (STField<int>(iVar5,0xC) != 0)) {
      pRVar3->field_0451->field_0004 = 0;
      do {
        pAVar1 = pRVar3->field_0451;
        uVar2 = pAVar1->field_0004;
        if ((uint)pAVar1->field_000C <= uVar2) goto LAB_005750c2;
        iVar6 = *(int *)&pAVar1->field_0x8 * uVar2 + pAVar1[1].field_000C;
        pAVar1->field_0004 = uVar2 + 1;
        if (iVar6 == 0) goto LAB_005750c2;
      } while (STField<int>(iVar5,0xC) != STField<int>(iVar6,0x8));
      if (iVar6 == 0) {
LAB_005750c2:
        st::fn_006AB060((int *)(iVar5 + 0xc));
      }
    }
    param_1 = (RecoveredRecord_00575030_3480E3A1 *)((int)param_1 + iVar4 * -4);
    param_3_after_write = param_3_after_write + -1;
    if (param_3_after_write == 0) {
      return;
    }
  } while( true );
}

// 00575120 FUN_00575120
#line 4 "decomp/ST.exe/functions/00575120/decomp.c"
void __thiscall
st::fn_00575120(void *this,RecoveredRecordView_005745E0_17311247 *param_1,int param_2,int param_3)

{
  uint *puVar1;
  int iVar2;
  int iVar3;
  uint *puVar4;
  undefined4 *local_8;

  iVar3 = 6;
  iVar2 = (int)*(short *)&param_1->field_0x2 * (int)*(short *)param_1;
  iVar2 = STSignedDiv4(iVar2);
  puVar4 = reinterpret_cast<uint *>((&param_1[1].field_0x5 + (iVar2 * 5 + param_2 + (*(short *)param_1 * param_3) / 2) * 4));
  local_8 = (undefined4 *)this;
  do {
    puVar1 = (undefined4 *)*puVar4;
    if (puVar1 != nullptr) {
      puVar1[6] = 0;
      st::fn_004016C2(param_1,puVar1);
    }
    puVar4 = puVar4 + -iVar2;
    iVar3 = iVar3 + -1;
  } while (iVar3 != 0);
  /* ST_CALLSITE[00575194]: CALL 0x006aac70; direct=006AAC70 Library::DKW::LIB::MemAlloc; [STCallResultViewApplier] presentation_only; exact direct-call result=pointer:/undefined4; source view only; no Ghidra override */
  local_8 = (undefined4 *)st::fn_006AAC70((uint)param_1->field_0004 * (uint)param_1->field_0004);
  st::fn_00404B79(reinterpret_cast<RecoveredRecordView_00574920_F0A9E3AD *>(param_1),param_2,param_3,local_8);
  st::fn_006AB060(&local_8);
  return;
}

// 00575460 FUN_00575460
#line 4 "decomp/ST.exe/functions/00575460/decomp.c"
void __cdecl st::fn_00575460(RecoveredRecordView_00575460_D990C64A *param_1)

{
  undefined4 *element;
  int *element_00;
  AnonNested_AnonShape_00575460_06C413C6_0451_3D38181E *pAVar1;
  uint uVar2;
  AnonNested_AnonShape_00575460_06C413C6_044D_A1003587 *pAVar3;
  ST3DSMAPContext *pSVar4;
  RecoveredRecordView_00575460_D990C64A *pRVar5;
  DArrayTy *array;
  int iVar6;
  int *piVar7;
  int local_8;

  pRVar5 = param_1;
  pSVar4 = g_sT3DSMAPContext_0080760C;
  if (g_sT3DSMAPContext_0080760C != nullptr) {
    st::fn_006DBCF0(g_sT3DSMAPContext_0080760C);
    st::fn_0072E2B0(reinterpret_cast<HoloTy *>(pSVar4));
    g_sT3DSMAPContext_0080760C = nullptr;
  }
  if (param_1 != nullptr) {
    array = st::fn_006AE290(nullptr,0x14,4,0x14);
    param_1->field_0451->field_0004 = 0;
    while( true ) {
      pAVar1 = param_1->field_0451;
      uVar2 = pAVar1->field_0004;
      if ((uint)pAVar1->field_000C <= uVar2) break;
      iVar6 = *(int *)&pAVar1->field_0x8 * uVar2 + pAVar1[1].field_000C;
      pAVar1->field_0004 = uVar2 + 1;
      if (iVar6 == 0) break;
      element = (undefined4 *)(iVar6 + 8);

      st::fn_006AE1C0(array,element);
      st::fn_006A5E90((short *)*element);
    }
    st::fn_006AE110(reinterpret_cast<DArrayTy *>(param_1->field_0451));
    param_1->field_0451 = nullptr;
    local_8 = 0;
    if (0 < param_1->field_0455) {
      auto param_1_after_write = reinterpret_cast<RecoveredRecordView_00575460_D990C64A *>(&param_1->field_0x459); /* compiler stack-slot lifetime split */
      do {
        iVar6 = *(int *)param_1_after_write;
        if ((iVar6 != 0) && (element_00 = (int *)(iVar6 + 0xc), STField<int>(iVar6,0xC) != 0)) {
          array->iteratorIndex = 0;
          do {
            uVar2 = array->iteratorIndex;
            if (array->count <= uVar2) goto LAB_0057554f;
            piVar7 = DArrayAt<int>(array, uVar2);
            array->iteratorIndex = uVar2 + 1;
            if (piVar7 == nullptr) goto LAB_0057554f;
          } while (*element_00 != *piVar7);
          if (piVar7 == nullptr) {
LAB_0057554f:

            st::fn_006AE1C0(array,element_00);
            st::fn_006AB060(element_00);
          }
          *element_00 = 0;
        }
        local_8 = local_8 + 1;
        param_1_after_write = reinterpret_cast<RecoveredRecordView_00575460_D990C64A *>(reinterpret_cast<byte *>(param_1_after_write) + 0x4);
      } while (local_8 < pRVar5->field_0455);
    }
    st::fn_006AE110(array);
  }
  pRVar5->field_044D->field_0004 = 0;
  while( true ) {
    pAVar3 = pRVar5->field_044D;
    uVar2 = pAVar3->field_0004;
    if ((uint)pAVar3->field_000C <= uVar2) break;
    iVar6 = *(int *)&pAVar3->field_0x8 * uVar2 + pAVar3[1].field_000C;
    pAVar3->field_0004 = uVar2 + 1;
    if (iVar6 == 0) break;
    st::fn_006A5E90(*(short **)(iVar6 + 4));
  }
  st::fn_006AE110(reinterpret_cast<DArrayTy *>(pRVar5->field_044D));
  pRVar5->field_044D = nullptr;
  return;
}

// 00575640 FUN_00575640
#line 4 "decomp/ST.exe/functions/00575640/decomp.c"
void __cdecl
st::fn_00575640(RecoveredRecord_00575640_E6D414E2 *param_1,undefined4 *param_2,short *param_3)

{
  uint uVar1;
  RecoveredRecord_00575640_E6D414E2 *pRVar2;
  short sVar3;
  int iVar4;
  int iVar5;
  ushort *puVar6;
  uint uVar7;
  short *psVar8;
  uint uVar9;
  byte *puVar10;
  int iVar11;
  int iVar12;
  int local_1c;
  RecoveredRecord_00575640_E6D414E2 *local_18;
  int local_14;
  uint local_8;
  RecoveredRecord_00575640_E6D414E2 *psVar9;

  pRVar2 = param_1;
  iVar4 = (int)*(short *)param_1 * (int)*(short *)&param_1->field_0x2;
  uVar9 = iVar4 * 10;
  local_1c = 0;
  puVar10 = reinterpret_cast<byte *>((param_2));
  memset(puVar10, 0, uVar9); /* compiler bulk-zero initialization */
  if (0 < param_1->field_0455) {
    local_18 = param_1 + 1;
    do {
      iVar12 = *(int *)local_18;
      if (((iVar12 != 0) && (STField<short>(iVar12,0x8) != 0)) &&
         ((STField<byte>(iVar12,0x4F) & 0x40) == 0)) {
        uVar7 = 0x8000;
        local_8 = 8;
        uint param_1_after_write = 0x80; /* compiler stack-slot lifetime split */
        local_14 = 0;
        psVar8 = (short *)((int)param_2 +
                          ((int)STField<short>(iVar12,0x6) * (int)*(short *)pRVar2 +
                           (STField<short>(iVar12,0x8) + -1) * iVar4 + (int)STField<short>(iVar12,0x4)) * 2);
        if (STField<char>(iVar12,0x48) != '\0') {
          do {
            uVar1 = STField<uint>(iVar12,0x2C);
            if ((local_8 & uVar1) != 0) {
              if (((uint)param_1_after_write & uVar1) == 0) {
                sVar3 = (-(ushort)((uVar1 & uVar7) != 0) & 0x3fff) + 0xbfff;
              }
              else {
                sVar3 = -1;
              }
              *psVar8 = sVar3;
            }
            uVar1 = STField<uint>(iVar12,0x30);
            if ((local_8 & uVar1) != 0) {
              if (((uint)param_1_after_write & uVar1) == 0) {
                sVar3 = (-(ushort)((uVar1 & uVar7) != 0) & 0x3fff) + 0xbfff;
              }
              else {
                sVar3 = -1;
              }
              psVar8[1] = sVar3;
            }
            uVar1 = STField<uint>(iVar12,0x34);
            if ((local_8 & uVar1) != 0) {
              if (((uint)param_1_after_write & uVar1) == 0) {
                sVar3 = (-(ushort)((uVar1 & uVar7) != 0) & 0x3fff) + 0xbfff;
              }
              else {
                sVar3 = -1;
              }
              psVar8[*(short *)pRVar2] = sVar3;
            }
            uVar1 = STField<uint>(iVar12,0x38);
            if ((local_8 & uVar1) != 0) {
              if (((uint)param_1_after_write & uVar1) == 0) {
                sVar3 = (-(ushort)((uVar1 & uVar7) != 0) & 0x3fff) + 0xbfff;
              }
              else {
                sVar3 = -1;
              }
              psVar8[*(short *)pRVar2 + 1] = sVar3;
            }
            local_14 = local_14 + 1;
            psVar8 = psVar8 + -iVar4;
            param_1_after_write = ((int)param_1_after_write >> 1);
            local_8 = (int)local_8 >> 1;
            uVar7 = (int)uVar7 >> 1;
          } while (local_14 < (int)(uint)STField<byte>(iVar12,0x48));
        }
      }
      local_1c = local_1c + 1;
      local_18 = reinterpret_cast<RecoveredRecord_00575640_E6D414E2 *>(reinterpret_cast<byte *>(local_18) + 0x4);
    } while (local_1c < pRVar2->field_0455);
  }
  if (param_3 != nullptr) {

    RecoveredRecord_00575640_E6D414E2 * param_1_after_write_2 = static_cast<RecoveredRecord_00575640_E6D414E2 *>(st::fn_006AAC70(uVar9)); /* compiler stack-slot lifetime split */
    puVar10 = reinterpret_cast<byte *>((param_2));
    psVar9 = param_1_after_write_2;
    for (uVar7 = uVar9 >> 2; uVar7 != 0; uVar7 = uVar7 - 1) {
      *(undefined4 *)psVar9 = *puVar10;
      puVar10 = reinterpret_cast<byte *>((puVar10 + 1));
      psVar9 = reinterpret_cast<RecoveredRecord_00575640_E6D414E2 *>(reinterpret_cast<byte *>(psVar9) + 0x4);
    }
    for (uVar9 = uVar9 & 3; uVar9 != 0; uVar9 = uVar9 - 1) {
      *(undefined1 *)psVar9 = *(undefined1 *)puVar10;
      puVar10 = (byte *)((int)puVar10 + 1);
      psVar9 = reinterpret_cast<RecoveredRecord_00575640_E6D414E2 *>(reinterpret_cast<byte *>(psVar9) + 0x1);
    }
    iVar12 = 0;
    if (0 < *(short *)&pRVar2->field_0x2) {
      do {
        iVar5 = (int)*(short *)pRVar2;
        iVar11 = 0;
        auto param_3_after_write = reinterpret_cast<short *>((&param_1_after_write_2->field_0x0 + (iVar5 * iVar12 + iVar4 * 4) * 2)); /* compiler stack-slot lifetime split */
        if (0 < iVar5) {
          do {
            if (*param_3_after_write == 0) {

              st::fn_006AB090((int)param_1_after_write_2,iVar5,(int)*(short *)&pRVar2->field_0x2,5,iVar11,iVar12,4,-1
                           ,-1,-1);
            }
            iVar5 = (int)*(short *)pRVar2;
            iVar11 = iVar11 + 1;
            param_3_after_write = param_3_after_write + 1;
          } while (iVar11 < iVar5);
        }
        iVar12 = iVar12 + 1;
      } while (iVar12 < *(short *)&pRVar2->field_0x2);
    }
    short * param_3_after_write_2 = nullptr; /* compiler stack-slot lifetime split */
    local_1c = 5;
    do {
      iVar12 = 0;
      if (0 < *(short *)&pRVar2->field_0x2) {
        do {
          iVar5 = st::storage_bit_cast<int>(static_cast<uint32_t>(*(short *)pRVar2 * iVar12 + (int)param_3_after_write_2)) * 2;
          psVar8 = reinterpret_cast<short *>((&param_1_after_write_2->field_0x0 + iVar5));
          puVar6 = (undefined2 *)(iVar5 + (int)param_2);
          iVar5 = 0;
          if (0 < *(short *)pRVar2) {
            do {
              if (*psVar8 == 0) {
                *puVar6 = 0xfffe;
              }
              iVar5 = iVar5 + 1;
              psVar8 = psVar8 + 1;
              puVar6 = puVar6 + 1;
            } while (iVar5 < *(short *)pRVar2);
          }
          iVar12 = iVar12 + 1;
        } while (iVar12 < *(short *)&pRVar2->field_0x2);
      }
      param_3_after_write_2 = (short *)((int)param_3_after_write_2 + iVar4);
      local_1c = local_1c + -1;
    } while (local_1c != 0);
    st::fn_006AB060(&param_1_after_write_2);
  }
  return;
}

// 005759F0 FUN_005759f0
#line 4 "decomp/ST.exe/functions/005759F0/decomp.c"
/* WARNING: Unknown calling convention -- yet parameter storage is locked */
/* [STUnclaimedCodeApplier] Exact function entry recovered from thunk_target.
   Evidence: P:007A4118>005759D0

   [STPrototypeApplier] Propagated return.
   Evidence: 005759F0 returns return of STAppC::STAppC @ 005759FF
   [STAbiConsistencyApplier] unknown_convention_return_revert target=return:-1: return=/undefined1
   Evidence: automation-owned propagated return is deferred until the wrapper calling convention and
   live-in parameter storage are recovered */

void st::fn_005759F0(void)

{
  /* ST_CALLSITE[005759FA]: CALL 0x0040121c; direct=0040121C STAppC::STAppC */
  st::fn_0040121C(reinterpret_cast<STAppC *>(&DAT_00807620),st::machine_word_boundary_cast<undefined4>(g_objectFactoryRegistry));
  return;
}

// 00575A10 FUN_00575a10
#line 4 "decomp/ST.exe/functions/00575A10/decomp.c"
undefined4 __stdcall st::fn_00575A10(HINSTANCE param_1,undefined4 param_2,undefined4 param_3,int param_4)

{
  alignas(4) byte st_stack_frame[128];

  char *resourceString;
  int iVar1;
  int iVar2;
  InternalExceptionFrame local_60;
  byte *local_1c;
  void *local_14;
  byte *puStack_10;
  undefined *puStack_c;
  uint local_8;
  local_8 = 0xffffffff;
  puStack_c = (undefined *)&DAT_0079b118;
  puStack_10 = (byte *)&st_image_0072D964;
  local_14 = ExceptionList;
  local_1c = (st_stack_frame + 8);
  ExceptionList = &local_14;
  /* ST_CALLSITE[00575A3B]: CALL dword ptr [0x0085bc4c]; [STCallResultViewApplier] presentation_only; exact direct-call result=/WinDef.h/HINSTANCE; source view only; no Ghidra override */
  g_hINSTANCE_00807618 = st::external_00000048(st::pointer_boundary_cast<LPCSTR>("st_string.dll"));
  if (st::machine_word_boundary_cast<uint>(g_hINSTANCE_00807618) == st::machine_word_boundary_cast<uint>((HMODULE)0x0)) {
    ExceptionList = local_14;
    return 0xffffffff;
  }
  resourceString = st::fn_006B0140(100,g_hINSTANCE_00807618);
  st::fn_0072F260(0,resourceString);

  st::fn_006AD190(0x18,st::mutable_c_string("dbg_msg.rpt"),0);
  st::fn_004046F6();
  local_8 = 0;
  local_60.previous = g_currentExceptionFrame;
  g_currentExceptionFrame = &local_60;

  iVar1 = st::fn_0072D7F0
                    (local_60.jumpBuffer,2,st::fn_0072DA21,0);
  if (iVar1 == 0) {
    local_1c = (st_stack_frame + 8);
    /* ST_CALLSITE[00575AD0]: CALL 0x004045f2; direct=004045F2 STAppC::InitApp */
    iVar2 = st::fn_004045F2(reinterpret_cast<STAppC *>(&DAT_00807620),param_1,param_2,param_3,param_4);
    if (iVar2 != 1) {
      ExceptionList = local_14;
      return 0;
    }

    st::fn_006E4FC0(reinterpret_cast<AppClassTy *>(&DAT_00807620));
    g_currentExceptionFrame = local_60.previous;
  }
  else {
    g_currentExceptionFrame = local_60.previous;
    local_1c = (st_stack_frame + 8);
    if ((iVar1 != -0x5001fff6) &&
       ((iVar1 < -0x5001fff4 || (local_1c = (st_stack_frame + 8), -0x5001fff3 < iVar1)))) {
      local_1c = (st_stack_frame + 8);
      /* ST_CALLSITE[00575B35]: CALL dword ptr [0x0085bdec] */
      st::external_00000081(g_hWnd_00806748,st::pointer_boundary_cast<LPCSTR>("Internal error"),st::pointer_boundary_cast<LPCSTR>("Internal error"),0);
    }
  }
  local_8 = 0xffffffff;
  if (DAT_0080fb76 == 0) {
    if (DAT_0080fb72 == 0) {
      ExceptionList = local_14;
      return 0;
    }
    /* ST_CALLSITE[00575BCD]: CALL dword ptr [0x0085bde8] */
    st::external_00000080((LPSTR)&DAT_0080f33a,st::mutable_c_string("%ssteditor.exe"),&CHAR_00h_00807680);
  }
  else {
    /* ST_CALLSITE[00575BAA]: CALL dword ptr [0x0085bde8] */
    st::external_00000080((LPSTR)&DAT_0080f33a,st::mutable_c_string("%s%s%s"),&CHAR_00h_00807680,st_global_0079B114,
              &DAT_0080f126);
  }
  /* ST_CALLSITE[00575BDD]: CALL dword ptr [0x0085bbc4] */
  st::external_00000026((LPCSTR)&DAT_0080f33a,1);
  ExceptionList = local_14;
  return 0;
}

// 00575C80 FUN_00575c80
#line 4 "decomp/ST.exe/functions/00575C80/decomp.c"
int __cdecl
st::fn_00575C80(RecoveredRecord_00575C80_99224805 *param_1,RecoveredRecord_00575C80_4DEA529C *param_2)

{
  return param_2->field_0014 - param_1->field_0014;
}

// 00576A60 CreateSTAlga
#line 4 "decomp/ST.exe/functions/00576A60/decomp.c"
/* [STUnclaimedCodeApplier] Exact function entry recovered from thunk_target.
   Evidence: P:007CA78C>00404B38

   [STObjectFactoryApplier] Central object factory for 0x0103 (ST_OBJECT_ST_ALGA).
   Evidence: registry[13] at 007CA788 stores type 0x0103 and executable pointer 00404B38; allocation
   size 76 uniquely matches /STAlgaC */

STAlgaC * __cdecl st::fn_00576A60(void)

{
  STAlgaC *this;


  this = STPointerBoundaryCast<STAlgaC *>(st::fn_006B04D0(0x4c));
  if (this != nullptr) {
    st::fn_006E60E0(this);
    this->vtable = &st_global_0079B188;
    return this;
  }
  return nullptr;
}

// 00577440 FUN_00577440
#line 4 "decomp/ST.exe/functions/00577440/decomp.c"
/* [STAbiConsistencyApplier] machine_parameter_pointer_role target=parameter:0: parameter=/void *32
   Evidence: generic machine-word parameter reaches only unscaled address bases: direct_reads=1,
   pointer_dereferences=7, scalar_uses=0; sites=0057746D dereference: MOV AL,byte ptr [ESI + 0x430]
   | 00577481 dereference: MOV EAX,dword ptr [ESI + 0x431] | 0057748F dereference: MOV ECX,dword ptr
   [ESI + 0x18] | 00577497 dereference: MOV ECX,dword ptr [ESI + 0x431] | 0057753A dereference: MOV
   byte ptr [ESI + EDI*0x4 + 0x28],DL | 0057754C dereference: MOV byte ptr [ESI + EBX*0x4 + 0x29],DL
   | 00577565 dereference: MOV byte ptr [ESI + EBX*0x4 + 0x2a],DL */

void __fastcall st::fn_00577440(void *param_1)

{
  bool bVar1;
  int uVar2;
  DWORD DVar3;
  uint uVar3;
  int iVar4;
  int *piVar5;
  short sVar6;
  uint uVar7;
  uint *puVar8;
  uint local_8;


  uVar2 = st::fn_006E4D40(&DAT_00807620,static_cast<RecoveredRecord_006E4D40_7C2E54EF *>(param_1));
  if ((uVar2 == 1) && (DAT_00808784 == 0)) {
    if (STField<char>(param_1,0x430) == '\x01') {
      puVar8 = (uint *)((int)param_1 + 0x20);

      uVar3 = st::fn_006E51B0(STField<STAppC *>(param_1,0x18));

      iVar4 = st::fn_00718F40
                        (g_dDXContext_0080759C,(undefined4 *)((int)param_1 + 0x28),0,0x100,10,
                         (int *)((int)param_1 + 0x24),2,uVar3,puVar8);
      if (iVar4 == -4) {

        st::fn_006B0A20(reinterpret_cast<RecoveredGlobalRecordView_00854EB8 *>(g_dDXContext_0080759C),(int)param_1 + 0x28
                     ,0,0x100,0);
        STField<undefined1>(param_1,0x430) = 2;
      }
    }
    else if ((STField<char>(param_1,0x430) == '\x02') && (STField<int>(param_1,0x431) != 0)) {

      DVar3 = st::fn_006E51B0(STField<STAppC *>(param_1,0x18));
      piVar5 = STField<int *>(param_1,0x431);
      bVar1 = false;
      uVar3 = 0xffffffff;
      local_8 = 0x101;
      if (piVar5 != nullptr) {
        do {
          if (STField<uint>(piVar5,7) <= DVar3 - STField<int>(piVar5,0xb)) {
            sVar6 = 0;
            STField<DWORD>(piVar5,0xb) = DVar3;
            if (STField<char>(piVar5,6) == '\0') {
              STField<short>(piVar5,0xf) = STField<short>(piVar5,0xf) + 1;
            }
            else {
              STField<short>(piVar5,0xf) = STField<short>(piVar5,0xf) + -1;
            }
            if (STField<short>(piVar5,0xf) < 0) {
              if (STField<char>(piVar5,5) == '\0') {
                STField<undefined1>(piVar5,6) = 0;
                STField<undefined2>(piVar5,0xf) = 0;
              }
              else {
                STField<short>(piVar5,0xf) = STField<short>(piVar5,0x11) + -1;
              }
            }
            if (STField<short>(piVar5,0x11) <= STField<short>(piVar5,0xf)) {
              if (STField<char>(piVar5,5) == '\0') {
                STField<undefined1>(piVar5,6) = 1;
                sVar6 = STField<short>(piVar5,0x11) + -1;
              }
              STField<short>(piVar5,0xf) = sVar6;
            }
            uVar7 = st::storage_bit_cast<uint>(static_cast<uint32_t>(((byte *)piVar5)[1]));
            if (uVar7 < local_8) {
              local_8 = uVar7;
            }
            if ((int)uVar3 < (int)uVar7) {
              uVar3 = uVar7;
            }
            *(undefined1 *)((int)param_1 + uVar7 * 4 + 0x28) =
                 *(undefined1 *)(STField<short>(piVar5,0xf) * 3 + 0x13 + (int)piVar5);
            *(undefined1 *)((int)param_1 + st::storage_bit_cast<uint>(static_cast<uint32_t>(((byte *)piVar5)[1])) * 4 + 0x29) =
                 *(undefined1 *)(STField<short>(piVar5,0xf) * 3 + 0x14 + (int)piVar5);
            *(undefined1 *)((int)param_1 + st::storage_bit_cast<uint>(static_cast<uint32_t>(((byte *)piVar5)[1])) * 4 + 0x2a) =
                 *(undefined1 *)((int)piVar5 + (STField<short>(piVar5,0xf) + 7) * 3);
            bVar1 = true;
          }
          piVar5 = (int *)*piVar5;
        } while (piVar5 != nullptr);
        if (bVar1) {

          st::fn_006B0A20(reinterpret_cast<RecoveredGlobalRecordView_00854EB8 *>(g_dDXContext_0080759C),
                       (int)param_1 + local_8 * 4 + 0x28,local_8,(uVar3 - local_8) + 1,0);

          st::fn_006E5D90(static_cast<SystemClassTy *>(param_1));
          return;
        }
      }
    }
  }

  st::fn_006E5D90(static_cast<SystemClassTy *>(param_1));
  return;
}

// 005782D0 FUN_005782d0
#line 4 "decomp/ST.exe/functions/005782D0/decomp.c"
void __stdcall st::fn_005782D0(void)

{
  DebugSystemC *this;
  int iVar2;
  int iVar1;

  /* ST_CALLSITE[005782D2]: CALL 0x0072e530; direct=0072E530 Library::MSVCRT::FUN_0072e530; [STCallResultViewApplier] readability_validated; exact direct-call result=pointer:/DebugSystemC; signature=__cdecl;pointer:/DebugSystemC;/uint */
  this = st::pointer_boundary_cast<DebugSystemC *>(st::fn_0072E530(0x24));
  if (this == nullptr) {
    g_debugSystem_00811644 = nullptr;
  }
  else {
    /* ST_CALLSITE[005782E7]: CALL 0x00405dd0; direct=00405DD0 DebugSystemC::DebugSystemC */
    g_debugSystem_00811644 = st::fn_00405DD0(this,g_app_00806728);
  }
  g_debugSystem_00811644->field_0020 = 0;
  /* ST_CALLSITE[00578304]: CALL dword ptr [EDX] */
  iVar2 = (*g_debugSystem_00811644->vtable->InitSystem)(reinterpret_cast<SystemClassTy *>(g_debugSystem_00811644));
  if (iVar2 != 0) {
    st::fn_0040151E();
  }
  /* ST_CALLSITE[0057831D]: CALL 0x006e4650; direct=006E4650 AppClassTy::AddSystem */
  iVar1 = st::fn_006E4650(g_app_00806728,reinterpret_cast<int *>(g_debugSystem_00811644),0);
  if (iVar1 != 0) {
    st::fn_0040151E();
    g_debugSystem_00811644->field_0020 = 1;
    return;
  }
  g_debugSystem_00811644->field_0020 = 1;
  return;
}

// 00578370 FUN_00578370
#line 1 "decomp/ST.exe/functions/00578370/decomp.c"

void __stdcall st::fn_00578370(void)

{
  if (g_debugSystem_00811644 != nullptr) {
    if (g_debugSystem_00811644->field_0020 == 1) {
      st::fn_006E4B80(g_app_00806728,reinterpret_cast<RecoveredRecord_006E4B80_A7B295CE *>(g_debugSystem_00811644));
      st::fn_006E4D20(g_app_00806728,g_debugSystem_00811644);
    }
    /* ST_CALLSITE[005783A5]: CALL dword ptr [EDX + 0x4] */
    g_debugSystem_00811644->vfunc_04();
    st::fn_0072E2B0(reinterpret_cast<HoloTy *>(g_debugSystem_00811644));
    g_debugSystem_00811644 = nullptr;
  }
  return;
}

// 005783F0 FUN_005783f0
#line 4 "decomp/ST.exe/functions/005783F0/decomp.c"
/* [STPrototypeApplier] Propagated return.
   Evidence: 005783F0 returns return of sub_006E60A0 @ 00578416 */

int __fastcall st::fn_005783F0(RecoveredRecord_005783F0_545AD987 *param_1)

{
  int iVar1;
  uint local_24 [3];
  uint local_18;
  uint local_14;
  uint local_10;
  local_10 = param_1->field_0008;
  local_18 = 0;
  local_14 = 10;

  iVar1 = st::fn_006E60A0(param_1,local_24);
  return iVar1;
}

// 005792E0 FUN_005792e0
#line 4 "decomp/ST.exe/functions/005792E0/decomp.c"
int __thiscall st::fn_005792E0(void *this,undefined4 param_1,int param_2)

{
  uint uVar1;

  uVar1 = STField<int>(this,0x1c) * 0x41c64e6d + 0x3039;
  STField<uint>(this,0x1c) = uVar1;
  return (uVar1 >> 0x10) % 0x15 + 0x1e + param_2;
}

// 00579320 CreateSTCrab
#line 4 "decomp/ST.exe/functions/00579320/decomp.c"
/* [STUnclaimedCodeApplier] Exact function entry recovered from thunk_target.
   Evidence: P:007CA964>00401834 | P:007CA9A4>00401834

   [STObjectFactoryApplier] Central object factory for 0x013F (ST_OBJECT_ST_CRAB_013F).
   Evidence: registry[72] at 007CA960 stores type 0x013F and executable pointer 00401834; allocation
   size 641 uniquely matches /STCrabC */

STCrabC * __cdecl st::fn_00579320(void)

{
  STCrabC *pSVar1;

  /* ST_CALLSITE[00579325]: CALL 0x006b04d0; direct=006B04D0 FUN_006b04d0; [STCallResultViewApplier] readability_validated; exact direct-call result=pointer:/STCrabC; signature=__stdcall;pointer:/STCrabC;/uint */
  pSVar1 = st::pointer_boundary_cast<STCrabC *>(st::fn_006B04D0(0x281));
  if (pSVar1 != nullptr) {
    pSVar1 = st::fn_004057D6(pSVar1);
    return pSVar1;
  }
  return nullptr;
}

// 00579350 FUN_00579350
#line 4 "decomp/ST.exe/functions/00579350/decomp.c"
void __fastcall st::fn_00579350(RecoveredRecordView_00579350_91ECCCD1 *param_1)

{
  byte *this;
  int iVar2;
  uint uVar3;
  int iVar1;
  int iVar4;
  int local_EAX_315;
  int uVar2;
  short sVar5;

  sVar5 = param_1->field_0041;
  sVar5 = STBiasedDiv16(sVar5, 0xc9); /* exact signed 16-bit grid-index division */
  param_1->field_0047 = sVar5;
  param_1->field_005B = sVar5;
  sVar5 = param_1->field_0043;
  sVar5 = STBiasedDiv16(sVar5, 0xc9); /* exact signed 16-bit grid-index division */
  param_1->field_0049 = sVar5;
  param_1->field_005D = sVar5;
  sVar5 = param_1->field_0045;
  sVar5 = STBiasedDiv16(sVar5, 200); /* exact signed 16-bit grid-index division */
  param_1->field_004B = sVar5;
  param_1->field_005F = sVar5;

  iVar2 = st::fn_00401A3C(reinterpret_cast<RecoveredRecordView_0041C710_A35B7121 *>(param_1));
  this = &param_1->field_0x1d5;
  if (iVar2 == 0) {
    iVar2 = 0;

    uVar3 = st::fn_004052CC(reinterpret_cast<STT3DSprC *>(this));

    st::fn_006EABF0(param_1->field_0211,uVar3,iVar2);

    iVar1 = st::fn_004050D8(reinterpret_cast<RecoveredRecordView_0041CAF0_18493751 *>(param_1));
    if (iVar1 == 1) {
      iVar2 = 1;
    }
    else {
      iVar2 = 0;
    }
  }
  else {
    iVar2 = 1;

    uVar3 = st::fn_004052CC(reinterpret_cast<STT3DSprC *>(this));

    st::fn_006EABF0(param_1->field_0211,uVar3,iVar2);
    iVar2 = 1;
  }

  iVar4 = st::fn_004052CC(reinterpret_cast<STT3DSprC *>(this));
  st::fn_006E6870(param_1->field_0211,iVar4,iVar2);
  if ((param_1->field_0279 == 0xf6) || (param_1->field_0279 == 0xf7)) {

    uVar2 = st::fn_00404A3E((int)param_1->field_0041,(int)param_1->field_0043,
                               (int)param_1->field_0045);
    if (uVar2 < 0) {
      if (0x81 < param_1->field_0045) {
        param_1->field_0045 = param_1->field_0045 + -1;
      }
    }
    else {
      param_1->field_0045 = param_1->field_0045 + 1;
    }
  }
  else {

    local_EAX_315 =
         st::fn_00404A3E((int)param_1->field_0041,(int)param_1->field_0043,
                            (int)param_1->field_0045);
    if (local_EAX_315 < 0) {
      if (0x27 < param_1->field_0045) {
        param_1->field_0045 = param_1->field_0045 + -2;
      }
    }
    else {
      param_1->field_0045 = param_1->field_0045 + 2;
    }
  }
  if (param_1->field_0239 == 1) {
    iVar2 = (int)param_1->field_0041 - (int)param_1->field_004E;
    if (iVar2 < 0) {
      iVar2 = -iVar2;
    }
    if (iVar2 < 8) {
      iVar2 = (int)param_1->field_0043 - (int)*(short *)&param_1->field_0x50;
      if (iVar2 < 0) {
        iVar2 = -iVar2;
      }
      if (iVar2 < 8) goto LAB_00579591;
    }
    iVar4 = param_1->field_0241 + param_1->field_0245;
    param_1->field_0241 = iVar4;
    iVar2 = param_1->field_0249 + param_1->field_024D;
    param_1->field_0249 = iVar2;
    param_1->field_0041 = (short)(iVar4 + (iVar4 >> 0x1f & 0xffU) >> 8) + param_1->field_0251;
    param_1->field_0043 = (short)(iVar2 + (iVar2 >> 0x1f & 0xffU) >> 8) + param_1->field_0255;
  }
  else {
    if ((uint)param_1->field_023D < 0x10) goto LAB_005795a9;
LAB_00579591:

    iVar2 = st::fn_0040104B(param_1,&param_1->field_004E,reinterpret_cast<short *>(&param_1->field_0x50),
                               reinterpret_cast<undefined2 *>(&param_1->field_0x6c));
    param_1->field_0239 = iVar2;
    param_1->field_023D = 0;
  }
LAB_005795a9:
  if (2 < g_playSystem_00802A38->field_00E4 - param_1->field_0235) {
    param_1->field_0235 = g_playSystem_00802A38->field_00E4;
    if ((*(short *)&param_1->field_0x6c == 7) || (*(short *)&param_1->field_0x6c < 3)) {
      param_1->field_0231 = (param_1->field_0231 + 1) % 6;
    }
    else {
      iVar2 = param_1->field_0231 + -1;
      param_1->field_0231 = iVar2;
      if (iVar2 < 0) {
        param_1->field_0231 = 5;
      }
    }
  }
  uVar3 = (uint)*(short *)&param_1->field_0x6c;
  if (((param_1->field_0279 == 0xf7) || (param_1->field_0279 == 0xf6)) &&
     (uVar3 = uVar3 + 4 & 0x80000007, (int)uVar3 < 0)) {
    uVar3 = (uVar3 - 1 | 0xfffffff8) + 1;
  }
  uVar3 = (((0x18 - st::storage_bit_cast<int>(static_cast<uint32_t>(uVar3 * 0x2d)) / 0xf) % 0x18 + (4 - DAT_008073fc) * 6) % 0x18) / 3;
  /* ST_CALLSITE[00579685]: CALL 0x00401064; direct=00401064 STT3DSprC::SetCurFase */
  st::fn_00401064(reinterpret_cast<STT3DSprC *>(this),'\r',uVar3);
  /* ST_CALLSITE[0057968E]: CALL 0x004030bc; direct=004030BC STT3DSprC::ShowCurFase */
  st::fn_004030BC(reinterpret_cast<STT3DSprC *>(this),'\r');
  /* ST_CALLSITE[005796A4]: CALL 0x00401064; direct=00401064 STT3DSprC::SetCurFase */
  st::fn_00401064(reinterpret_cast<STT3DSprC *>(this),'\x0e',param_1->field_0231 + uVar3 * 6);
  /* ST_CALLSITE[005796AD]: CALL 0x004030bc; direct=004030BC STT3DSprC::ShowCurFase */
  st::fn_004030BC(reinterpret_cast<STT3DSprC *>(this),'\x0e');
  param_1->field_023D = param_1->field_023D + 1;
  /* ST_CALLSITE[005796C3]: CALL dword ptr [EDX + 0xd8]; [STIndirectCallsiteApplier] exact slot 0xD8; mode=structural-presentation; signature=__thiscall;/undefined4;pointer:/void */
  STStructuralVirtualCall<undefined4>(param_1, 0xD8);
  return;
}

// 005797B0 FUN_005797b0
#line 4 "decomp/ST.exe/functions/005797B0/decomp.c"
/* [STPrototypeApplier] Propagated parameter 1.
   Evidence: 00579DC3 exact 2-byte output store from MOVSX at 00579D49 establishes signed source
   width 2

   [STPrototypeApplier] Propagated parameter 2.
   Evidence: 00579DC9 exact 2-byte output store from MOVSX at 00579D96 establishes signed source
   width 2

   [STReturnSemanticsApplier] machine_word_predicate.
   Evidence: every reachable RET is immediately dominated by an exact full-EAX definition of 0 or 1,
   and at least two resolved callers consume the machine word; machine CFG audit: used=2, ignored=0,
   unknown=0 */

int __thiscall st::fn_005797B0(void *this,short *param_1,short *param_2,undefined2 *param_3)

{
  int uVar1;
  uint *puVar1;
  int iVar3;
  int iVar2;
  uint uVar3;
  short sVar4;
  short sVar5;
  int iVar6;
  uint uVar7;
  int iVar8;
  int iVar9;
  bool bVar10;
  int local_18;
  int local_14;
  short local_10;
  int local_c;
  int local_8;

  iVar2 = 0;
  iVar9 = 0;
  sVar4 = STField<short>(this,0x41);
  sVar4 = STBiasedDiv16(sVar4, 0xc9); /* exact signed 16-bit grid-index division */
  sVar5 = STField<short>(this,0x43);
  STField<short>(this,0x47) = sVar4;
  sVar5 = STBiasedDiv16(sVar5, 0xc9); /* exact signed 16-bit grid-index division */
  iVar6 = (int)sVar4;
  local_c = iVar6 + -1;
  STField<short>(this,0x49) = sVar5;
  if (local_c < 0) {
    local_c = 0;
  }
  iVar8 = (int)sVar5;
  local_8 = iVar8 + -1;
  if (local_8 < 0) {
    local_8 = 0;
  }
  local_18 = iVar6 + 1;
  if ((int)g_worldGrid.sizeX <= iVar6 + 1) {
    local_18 = iVar6;
  }
  local_14 = iVar8 + 1;
  if ((int)g_worldGrid.sizeY <= iVar8 + 1) {
    local_14 = iVar8;
  }
  switch(STField<undefined2>(this,0x6c)) {
  case 0:
    if (iVar6 < 0) {
      iVar2 = STField<int>(this,0x1c);
    }
    else {
      iVar2 = STField<int>(this,0x1c);
    }
    uVar3 = iVar2 * 0x41c64e6d + 0x3039;
    STField<uint>(this,0x1c) = uVar3;
    iVar2 = (uVar3 >> 0x10) % ((local_18 - iVar6) + 1U) + iVar6;
    local_8 = iVar2 - STField<short>(this,0x47);
    iVar9 = STField<short>(this,0x49) + local_8;
    local_8 = STField<short>(this,0x49) - local_8;
    if (local_8 < 0) goto LAB_00579a6c;
LAB_005798e8:
    uVar3 = STField<int>(this,0x1c) * 0x41c64e6d + 0x3039;
    goto LAB_00579a7a;
  case 1:
    if (local_8 < 0) {
      iVar2 = STField<int>(this,0x1c);
    }
    else {
      iVar2 = STField<int>(this,0x1c);
    }
    uVar3 = iVar2 * 0x41c64e6d + 0x3039;
    STField<uint>(this,0x1c) = uVar3;
    local_c = (int)STField<short>(this,0x47);
    iVar9 = (uVar3 >> 0x10) % ((iVar8 - local_8) + 1U) + local_8;
    if (local_c < 0) {
      uVar3 = STField<int>(this,0x1c) * 0x41c64e6d + 0x3039;
    }
    else {
LAB_00579baa:
      uVar3 = STField<int>(this,0x1c) * 0x41c64e6d + 0x3039;
    }
    goto LAB_00579bc9;
  case 2:
    if (local_8 < 0) {
      iVar2 = STField<int>(this,0x1c);
    }
    else {
      iVar2 = STField<int>(this,0x1c);
    }
    uVar3 = iVar2 * 0x41c64e6d + 0x3039;
    STField<uint>(this,0x1c) = uVar3;
    iVar9 = (uVar3 >> 0x10) % ((iVar8 - local_8) + 1U) + local_8;
    local_c = STField<short>(this,0x49) - iVar9;
    local_18 = STField<short>(this,0x47) + local_c;
    local_c = STField<short>(this,0x47) - local_c;
    if (-1 < local_c) goto LAB_00579b56;
LAB_005799a8:
    uVar3 = STField<int>(this,0x1c) * 0x41c64e6d + 0x3039;
    STField<uint>(this,0x1c) = uVar3;
    break;
  case 3:
    if (local_c < 0) {
      iVar2 = STField<int>(this,0x1c);
    }
    else {
      iVar2 = STField<int>(this,0x1c);
    }
    uVar3 = iVar2 * 0x41c64e6d + 0x3039;
    STField<uint>(this,0x1c) = uVar3;
    iVar2 = (uVar3 >> 0x10) % ((iVar6 - local_c) + 1U) + local_c;
    iVar9 = (int)STField<short>(this,0x49);
    if (local_8 < 0) {
      uVar3 = STField<int>(this,0x1c) * 0x41c64e6d + 0x3039;
      goto LAB_00579a7a;
    }
    goto LAB_00579a6c;
  case 4:
    if (local_c < 0) {
      iVar2 = STField<int>(this,0x1c);
    }
    else {
      iVar2 = STField<int>(this,0x1c);
    }
    uVar3 = iVar2 * 0x41c64e6d + 0x3039;
    STField<uint>(this,0x1c) = uVar3;
    iVar2 = (uVar3 >> 0x10) % ((iVar6 - local_c) + 1U) + local_c;
    local_8 = STField<short>(this,0x47) - iVar2;
    iVar9 = STField<short>(this,0x49) + local_8;
    local_8 = STField<short>(this,0x49) - local_8;
    if (-1 < local_8) goto LAB_005798e8;
LAB_00579a6c:
    uVar3 = STField<int>(this,0x1c) * 0x41c64e6d + 0x3039;
LAB_00579a7a:
    STField<uint>(this,0x1c) = uVar3;
    iVar9 = (uVar3 >> 0x10) % ((iVar9 - local_8) + 1U) + local_8;
    goto LAB_00579bdd;
  case 5:
    if (iVar8 < 0) {
      iVar2 = STField<int>(this,0x1c);
    }
    else {
      iVar2 = STField<int>(this,0x1c);
    }
    uVar3 = iVar2 * 0x41c64e6d + 0x3039;
    STField<uint>(this,0x1c) = uVar3;
    local_18 = (int)STField<short>(this,0x47);
    iVar9 = (uVar3 >> 0x10) % ((local_14 - iVar8) + 1U) + iVar8;
    if (local_c < 0) {
      uVar3 = STField<int>(this,0x1c) * 0x41c64e6d + 0x3039;
      STField<uint>(this,0x1c) = uVar3;
    }
    else {
      uVar3 = STField<int>(this,0x1c) * 0x41c64e6d + 0x3039;
      STField<uint>(this,0x1c) = uVar3;
    }
    break;
  case 6:
    if (iVar8 < 0) {
      iVar2 = STField<int>(this,0x1c);
    }
    else {
      iVar2 = STField<int>(this,0x1c);
    }
    uVar3 = iVar2 * 0x41c64e6d + 0x3039;
    STField<uint>(this,0x1c) = uVar3;
    iVar9 = (uVar3 >> 0x10) % ((local_14 - iVar8) + 1U) + iVar8;
    local_c = iVar9 - STField<short>(this,0x49);
    local_18 = STField<short>(this,0x47) + local_c;
    local_c = STField<short>(this,0x47) - local_c;
    if (-1 < local_c) goto LAB_005799a8;
LAB_00579b56:
    uVar3 = STField<int>(this,0x1c) * 0x41c64e6d + 0x3039;
    STField<uint>(this,0x1c) = uVar3;
    break;
  case 7:
    if (iVar8 < 0) {
      iVar2 = STField<int>(this,0x1c);
    }
    else {
      iVar2 = STField<int>(this,0x1c);
    }
    uVar3 = iVar2 * 0x41c64e6d + 0x3039;
    STField<uint>(this,0x1c) = uVar3;
    iVar9 = (uVar3 >> 0x10) % ((local_14 - iVar8) + 1U) + iVar8;
    local_c = (int)STField<short>(this,0x47);
    if (local_c < 0) goto LAB_00579baa;
    uVar3 = STField<int>(this,0x1c) * 0x41c64e6d + 0x3039;
LAB_00579bc9:
    STField<uint>(this,0x1c) = uVar3;
    break;
  default:
    goto switchD_0057988b_default;
  }
  iVar2 = (uVar3 >> 0x10) % ((local_18 - local_c) + 1U) + local_c;
LAB_00579bdd:
  if (iVar2 < 0) {
    iVar2 = 0;
  }
switchD_0057988b_default:
  if (g_worldGrid.sizeX <= iVar2) {
    iVar2 = g_worldGrid.sizeX + -1;
  }
  if (iVar9 < 0) {
    iVar9 = 0;
  }
  if (g_worldGrid.sizeY <= iVar9) {
    iVar9 = g_worldGrid.sizeY + -1;
  }
  sVar4 = STField<short>(this,0x45);
  local_10 = STBiasedDiv16(sVar4, 200); /* exact signed 16-bit grid-index division */
  local_14 = (short)((short)iVar2 * 0xc9 + 100);
  local_18 = (short)((short)iVar9 * 0xc9 + 100);
  local_8 = iVar9;
  do {
    while( true ) {
      while( true ) {
        while( true ) {

          uVar1 = st::fn_00404A3E(local_14,local_18,(int)STField<short>(this,0x45));
          sVar4 = (short)iVar2;
          if (uVar1 < 0) {
            puVar1 = st::fn_00405E48((int)sVar4,(short)local_8,(int)local_10);
            if ((puVar1 == nullptr) &&
               (((((sVar4 < 0 || (g_worldGrid.sizeX <= sVar4)) || ((short)local_8 < 0)) ||
                 ((g_worldGrid.sizeY <= (short)local_8 || (local_10 < 0)))) ||
                ((g_worldGrid.sizeZ <= local_10 ||
                 (STGridAt3D(g_worldGrid, sVar4, local_8, local_10).objects[0] ==
                  nullptr)))))) {
              if ((STField<short>(this,0x47) != iVar2) ||
                 (STField<short>(this,0x49) != local_8)) {
                *param_1 = (short)local_14;
                *param_2 = (short)local_18;
                iVar2 = local_14 - STField<short>(this,0x41);
                iVar9 = local_18 - STField<short>(this,0x43);
                STField<int>(this,0x245) = iVar2;
                STField<int>(this,0x24d) = iVar9;

                iVar3 = st::fn_006ACF0D(0,0,0,iVar2,iVar9,0);
                STField<undefined4>(this,0x249) = 0;
                STField<undefined4>(this,0x241) = 0;
                STField<int>(this,0x245) = (STField<int>(this,0x245) << 9) / iVar3;
                iVar2 = (STField<int>(this,0x24d) << 9) / iVar3;
                STField<int>(this,0x24d) = iVar2;
                sVar4 = STField<short>(this,0x41);
                STField<int>(this,0x251) = (int)sVar4;
                sVar5 = STField<short>(this,0x43);
                STField<int>(this,0x255) = (int)sVar5;
                /* ST_PSEUDO[packed_or_unaligned_piece]: expected named packed member, bit extract/compose, or unaligned load */
                uVar7 = CONCAT22(sVar5 >> 0xf,STField<undefined2>(this,0x45));
                /* ST_CALLSITE[00579E50]: CALL dword ptr [EBX + 0x10]; [STIndirectCallsiteApplier] exact slot 0x10; mode=structural-presentation; signature=__thiscall;/undefined4;pointer:/void;/undefined4;/undefined4;/undefined4;/undefined4;/undefined4;/undefined4 */
                /* ST_PSEUDO[packed_or_unaligned_piece]: expected named packed member, bit extract/compose, or unaligned load */
                sVar4 = STStructuralVirtualCall<undefined4>(this, 0x10, STReplaceLowWord(st::storage_bit_cast<uint32_t>(static_cast<uint32_t>(iVar2)), (uint16_t)(sVar4)), CONCAT22(sVar4 >> 0xf,sVar5), uVar7, local_14, local_18, uVar7);
                uVar3 = (short)((sVar4 / 0x2d + 3) - (short)((int)sVar4 / -0x4c000000)) &
                        0x80000007;
                if ((int)uVar3 < 0) {
                  uVar3 = (uVar3 - 1 | 0xfffffff8) + 1;
                }
                *param_3 = (short)uVar3;
                return 1;
              }
              goto cf_common_exit_00579E8F;
            }
          }
          bVar10 = iVar2 - STField<short>(this,0x47) < 0;
          if (iVar2 == STField<short>(this,0x47) || bVar10) break;
          iVar2 = iVar2 + -1;
          local_14 = (short)(sVar4 + 99 + (short)iVar2 * 200);
          if (iVar2 < 0) goto cf_common_exit_00579E8F;
        }
        if (!bVar10) break;
        iVar2 = iVar2 + 1;
        local_14 = (short)(sVar4 + 0x65 + (short)iVar2 * 200);
      }
      bVar10 = -1 < local_8 - STField<short>(this,0x49);
      if (local_8 != STField<short>(this,0x49) && bVar10) break;
      if (bVar10) goto cf_common_exit_00579E8F;
      local_18 = (short)((short)local_8 + 0x65 + (short)(local_8 + 1) * 200);
      local_8 = local_8 + 1;
    }
    iVar9 = local_8 + -1;
    local_18 = (short)((short)local_8 + 99 + (short)iVar9 * 200);
    local_8 = iVar9;
  } while (-1 < iVar9);
cf_common_exit_00579E8F:
  uVar3 = (int)STField<short>(this,0x6c) + 1U & 0x80000007;
  if ((int)uVar3 < 0) {
    uVar3 = (uVar3 - 1 | 0xfffffff8) + 1;
  }
  *param_3 = (short)uVar3;
  return 0;
}

// 0057A0B0 FUN_0057a0b0
#line 4 "decomp/ST.exe/functions/0057A0B0/decomp.c"
undefined4 __cdecl
st::fn_0057A0B0(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
            undefined4 param_5)

{
  uint local_2c [5];
  uint local_18;
  uint local_14;
  uint local_c;
  uint local_8;
  memset(local_2c, 0, 0x28); /* compiler bulk-zero initialization */
  local_2c[1] = param_5;
  local_18 = param_2;
  local_c = param_1;
  local_8 = param_4;
  local_2c[0] = 0x10e;
  local_2c[2] = 0;
  local_2c[3] = 1;
  local_14 = param_3;
  /* ST_CALLSITE[0057A10F]: CALL dword ptr [EDX + 0x8] */
  g_playSystem_00802A38->vfunc_8(0x13f,nullptr,reinterpret_cast<int *>(&param_5),(short)local_2c,0);
  return param_5;
}

// 0057A140 FUN_0057a140
#line 4 "decomp/ST.exe/functions/0057A140/decomp.c"
/* [STSwitchEnumApplier] Switch target param_2 uses
   /SubmarineTitans/Recovered/Enums/Global_sub_0057A140_param_2Enum. Cases:
   CASE_E6=230;CASE_E7=231;CASE_E8=232;CASE_E9=233;CASE_EA=234;CASE_EB=235;CASE_F2=242;CASE_F3=243;CASE_F4=244;CASE_F5=245;CASE_F6=246;CASE_F7=247;CASE_F8=248;CASE_F9=249;CASE_FA=250;CASE_FB=251

   [STPrototypeApplier] Propagated parameter 6.
   Evidence: 0044C130 -> 0057A140 @ 0044C43B

   [STPrototypeApplier] Propagated parameter 0.
   Evidence: 0044C130 -> 0057A140 @ 0044C43B; STAllPlayersC::GetTOBJImage parameter param_1 */

void __cdecl
st::fn_0057A140(int param_1,Global_sub_0057A140_param_2Enum param_2,int param_3,undefined4 *param_4,
            char *param_5,undefined1 *param_6,STAllPlayersC_GetTOBJImage_param_2Enum *param_7)

{
  char cVar1;
  uint uVar2;
  char *pcVar4;
  char *pcVar5;

  *param_4 = 0;
  *param_5 = '\0';
  *param_6 = 0x1d;
  *param_7 = 0;
  if ((param_3 == 0xe) || (param_3 == 0xc)) {
    switch(param_2) {
    case CASE_E6:
      pcVar4 = st::mutable_c_string("shark1");
      break;
    case CASE_E7:
      pcVar4 = st::mutable_c_string("fish1");
      break;
    case CASE_E8:
      pcVar4 = st::mutable_c_string("fish_b");
      break;
    case CASE_E9:
      pcVar4 = st::mutable_c_string("fish_gr");
      break;
    case CASE_EA:
      pcVar4 = &CHAR_s_007cae4c;
      break;
    case CASE_EB:
      pcVar4 = &CHAR_z_007cae44;
      break;
    default:
      goto switchD_0057a18b_caseD_ec;
    case CASE_F2:
    case CASE_F3:
    case CASE_F4:
    case CASE_F5:
      pcVar4 = st::mutable_c_string("crab2b");
      break;
    case CASE_F6:
    case CASE_F7:
      pcVar4 = st::mutable_c_string("langus1");
      break;
    case CASE_F8:
    case CASE_F9:
      pcVar4 = st::mutable_c_string("octopus1");
      break;
    case CASE_FA:
    case CASE_FB:
      pcVar4 = &CHAR_m_007cae18;
    }
    uVar2 = 0xffffffff;
    do {
      pcVar5 = pcVar4;
      if (uVar2 == 0) break;
      uVar2 = uVar2 - 1;
      pcVar5 = pcVar4 + 1;
      cVar1 = *pcVar4;
      pcVar4 = pcVar5;
    } while (cVar1 != '\0');
    uVar2 = ~uVar2;
    pcVar4 = pcVar5 + -uVar2;
    memmove(param_5, pcVar4, uVar2); /* compiler REP MOVS byte copy */
    *param_4 = st::machine_word_boundary_cast<undefined4>(PTR_0080676c);
  }
switchD_0057a18b_caseD_ec:
  return;
}

// 0057B670 FUN_0057b670
#line 4 "decomp/ST.exe/functions/0057B670/decomp.c"
/* [STPrototypeApplier] Propagated parameter 3.
   Evidence: 0057B670 -> 00416270 @ 0057B716 | 0057B670 -> 0057A2C0 @ 0057B6F7

   [STPrototypeApplier] Propagated parameter 4.
   Evidence: 0057B670 -> 00416270 @ 0057B716 | 0057B670 -> 0057A2C0 @ 0057B6F7

   [STPrototypeApplier] Propagated parameter 1.
   Evidence: 0057B670 -> 00416270 @ 0057B716 */

undefined4 __cdecl
st::fn_0057B670(RecoveredRecord_0057B670_1C4E1DA6 *param_1,uint *param_2,uint param_3,short *param_4,
            short *param_5)

{
  ushort uVar1;
  RecoveredRecord_0057B670_1C4E1DA6 *this;
  uint uVar2;
  int iVar3;
  int iVar4;
  uint uVar5;
  uint local_60 [5];
  ushort local_4c;
  ushort local_4a;
  ushort local_48;
  ushort local_46;
  ushort local_44;
  ushort local_42;
  short local_40;
  short local_3e;
  short local_3c;
  ushort local_3a;
  RecoveredRecord_0057B670_1C4E1DA6 *local_38;
  byte local_34;
  uint local_33;
  ushort local_2f;
  AnonShape_0057B670_357441D5 *local_8;

  this = param_1;
  uVar5 = 0;
  local_8 = nullptr;
  /* ST_PSEUDO[stack_slot_reuse]: compiler reused a dead incoming argument slot; split the post-write lifetime into a local variable */
  if (param_1 == nullptr) {
    return 1;
  }
  if (((uint)param_2 & 0xff) != 0) {
    if (((uint)param_2 & 0xff) != 1) {
      return 1;
    }

    st::fn_00405D3A(reinterpret_cast<int *>(param_1),param_3,reinterpret_cast<int *>(&local_8));
    goto LAB_0057b6ff;
  }
  if (param_1->field_0259 == 0x99) {
    iVar4 = 0x15e;
LAB_0057b6da:
    param_1 = (RecoveredRecord_0057B670_1C4E1DA6 *)0x3fc00000;
  }
  else {
    if (param_1->field_0259 != 0xb7) {
      iVar4 = 400;
      goto LAB_0057b6da;
    }
    iVar4 = 0xfa;
    param_1 = (RecoveredRecord_0057B670_1C4E1DA6 *)0x3f000000;
  }

  st::fn_00402D33(reinterpret_cast<RecoveredRecordView_0057A2C0_3DDE89E7 *>(this),param_3,reinterpret_cast<int *>(&local_8),param_4,
                     iVar4,param_1,param_5);
LAB_0057b6ff:
  if (local_8 != nullptr) {
    st::fn_004031E3(this,reinterpret_cast<uint *>(&param_2),reinterpret_cast<short *>(&param_5),reinterpret_cast<short *>(&param_4));
    if (this->field_0259 == 0x99) {
      param_1 = (RecoveredRecord_0057B670_1C4E1DA6 *)0xb4;
    }
    else if (this->field_0259 == 0xb7) {
      param_1 = (RecoveredRecord_0057B670_1C4E1DA6 *)0xb9;
    }
    else {
      param_1 = (RecoveredRecord_0057B670_1C4E1DA6 *)0x96;
    }
    if (0 < st::storage_bit_cast<int>(static_cast<uint32_t>(param_3 + 1))) {
      do {
        uVar2 = param_3;
        uVar1 = *(undefined2 *)&this->field_0x247;
        memset(local_60, 0, 0x58); /* compiler bulk-zero initialization */
        local_4c = *(undefined2 *)&this->field_0x245;
        local_60[3] = 1;
        local_60[2] = 1;
        local_60[1] = *(undefined4 *)&this->field_0x24;
        local_48 = *(undefined2 *)&this->field_0x249;
        local_2f = *(undefined2 *)&this[1].field_0x5;
        local_33 = *(undefined4 *)&this[1].field_0x1;
        local_34 = ((undefined1 *)this)[1];
        local_60[0] = 0x28;
        local_46 = STPiece<0,2>(param_2);
        local_44 = STPiece<0,2>(param_5);
        local_42 = STPiece<0,2>(param_4);
        local_4a = uVar1;
        if (uVar5 == param_3) {

          iVar3 = st::fn_006ACF0D((int)*(short *)&this->field_0x3a,(int)*(short *)&this->field_0x3c,
                               (int)*(short *)&this->field_0x3e,(int)*(short *)&this->field_0x34,
                               (int)*(short *)&this->field_0x36,(int)*(short *)&this->field_0x38);
          if (iVar3 == 0) {
            local_40 = local_8[uVar5 - 1].field_0000;
            local_3e = local_8[uVar5 - 1].field_0002;
            local_3c = local_8[uVar5 - 1].field_0004;
          }
          else {
            local_40 = (short)((((int)*(short *)&this->field_0x3a - (int)*(short *)&this->field_0x34
                                ) * 100) / iVar3) + (short)param_2;
            local_3e = (short)((((int)*(short *)&this->field_0x3c - (int)*(short *)&this->field_0x36
                                ) * 100) / iVar3) + (short)param_5;
            local_3c = (short)((((int)*(short *)&this->field_0x3e - (int)*(short *)&this->field_0x38
                                ) * 100) / iVar3) + (short)param_4;
          }
        }
        else {
          local_40 = local_8[uVar5].field_0000;
          local_3e = local_8[uVar5].field_0002;
          local_3c = local_8[uVar5].field_0004;
        }
        local_38 = param_1;
        local_3a = local_8[uVar5].field_0006;
        /* ST_CALLSITE[0057B8C0]: CALL dword ptr [EDX + 0x8] */
        g_playSystem_00802A38->vfunc_8(0x106,nullptr,nullptr,(short)local_60,0);
        uVar5 = uVar5 + 1;
      } while ((int)uVar5 < st::storage_bit_cast<int>(static_cast<uint32_t>(uVar2 + 1)));
    }
    if (local_8 != nullptr) {
      st::fn_006AB060(&local_8);
    }
  }
  return 1;
}

// 0057B990 FUN_0057b990
#line 4 "decomp/ST.exe/functions/0057B990/decomp.c"
/* [STPrototypeApplier] Propagated parameter 3.
   Evidence: raw retained-width parameter lifetime: width=2, reads=1, sites=0057B9C4 MOV CX,word ptr
   [EBP + 0x14] */

void __cdecl
st::fn_0057B990(undefined4 param_1,undefined4 param_2,RecoveredRecord_0057B990_72164111 *param_3,
            ushort param_4,undefined2 param_5,undefined4 param_6,undefined4 param_7)

{
  int iVar1;
  uint local_40 [5];
  undefined4 *local_2c;
  uint local_20 [3];
  ushort local_14;
  ushort local_12;

  if (param_3 != nullptr) {
    memset(local_40, 0, 0x20); /* compiler bulk-zero initialization */
    iVar1 = 0;
    memset(local_20, 0, 0x1c); /* compiler bulk-zero initialization */
    local_20[2] = param_1;
    local_20[0] = param_2;
    local_14 = param_5;
    local_12 = param_4;
    local_40[2] = param_3->field_0008;
    local_20[1] = param_6;
    local_2c = local_20;
    local_40[3] = 2;
    local_40[4] = param_7;
    /* ST_CALLSITE[0057B9FB]: CALL dword ptr [EDX + 0x18] */
    (*g_playSystem_00802A38->vtable->SendMessage)
              (reinterpret_cast<SystemWithNamedObjClassTy *>(g_playSystem_00802A38),(int)local_40);
  }
  return;
}

// 0057BA30 FUN_0057ba30
#line 4 "decomp/ST.exe/functions/0057BA30/decomp.c"
int __cdecl st::fn_0057BA30(void *param_1,int param_2)

{
  int iVar1;
  int iVar2;
  void *pvVar3;
  int iVar4;
  short sVar5;
  short sVar6;
  short sVar7;
  int local_24;
  int local_1c;
  int local_18;
  int local_14;
  int local_10;
  int local_c;
  short local_6;

  pvVar3 = param_1;
  local_24 = 0;
  local_1c = (param_2 + -1) / 0xc9 + 1;
  if (param_1 == nullptr) {
    return 0;
  }
  st::fn_004031E3(param_1,(uint *)((int)&param_1 + 2),(short *)((int)&param_2 + 2),&local_6);
  local_18 = STPiece<2,2>(param_2) + 1 + local_1c;
  local_14 = STPiece<2,2>(param_2) - local_1c;
  local_c = STPiece<2,2>(param_1) - local_1c;
  local_10 = STPiece<2,2>(param_1) + 1 + local_1c;
  iVar4 = local_6 - local_1c;
  local_1c = local_6 + 1 + local_1c;
  if (local_14 < 0) {
    local_14 = 0;
  }
  if (local_c < 0) {
    local_c = 0;
  }
  if (iVar4 < 0) {
    iVar4 = 0;
  }
  if (g_worldGrid.sizeY < local_18) {
    local_18 = (int)g_worldGrid.sizeY;
  }
  if (g_worldGrid.sizeX < local_10) {
    local_10 = (int)g_worldGrid.sizeX;
  }
  if (4 < local_1c) {
    local_1c = 4;
  }
  for (; iVar2 = local_14, iVar4 < local_1c; iVar4 = iVar4 + 1) {
    for (; iVar1 = local_c, iVar2 < local_18; iVar2 = iVar2 + 1) {
      for (; iVar1 < local_10; iVar1 = iVar1 + 1) {
        sVar7 = (short)iVar1;
        if ((((-1 < sVar7) && (sVar7 < g_worldGrid.sizeX)) && (sVar6 = (short)iVar2, -1 < sVar6)) &&
           (((sVar6 < g_worldGrid.sizeY && (sVar5 = (short)iVar4, -1 < sVar5)) &&
            ((sVar5 < g_worldGrid.sizeZ &&
             (STGridAt3D(g_worldGrid, sVar7, sVar6, sVar5).objects[0] != nullptr)))))) {
          local_24 = local_24 + 1;
          st::fn_0040439F(STField<undefined4>(pvVar3,0x24),DAT_007e6620,
                             reinterpret_cast<RecoveredRecord_0057B990_72164111 *>(STGridAt3D(g_worldGrid, sVar7, sVar6, sVar5).objects[0]),
                             (ushort)STField<undefined4>(pvVar3,0x25e),
                             STField<undefined2>(pvVar3,0x262),0xac,0x110);
        }
      }
    }
  }
  return local_24;
}

// 0057BC50 FUN_0057bc50
#line 4 "decomp/ST.exe/functions/0057BC50/decomp.c"
int __cdecl
st::fn_0057BC50(int param_1,int param_2,int param_3,int param_4,int param_5,int param_6,int param_7,
            int param_8,int param_9)

{
  int iVar1;

  iVar1 = (param_6 * param_6) / 10000 + (param_5 * param_5) / 10000 + (param_4 * param_4) / 10000;
  if (iVar1 != 0) {
    return ((param_7 - param_1) * param_4 + (param_8 - param_2) * param_5 +
           (param_9 - param_3) * param_6) / iVar1;
  }
  return 0;
}

// 0057CB30 FUN_0057cb30
#line 4 "decomp/ST.exe/functions/0057CB30/decomp.c"
void __fastcall st::fn_0057CB30(RecoveredRecordView_0057CB30_39CFDDE6 *param_1)

{
  int iVar1;

  iVar1 = (int)g_worldGrid.sizeY;
  if ((((g_worldGrid.sizeX + -1 < param_1->field_0257) || (param_1->field_0257 < 0)) ||
      (iVar1 + -1 < param_1->field_025B)) || (param_1->field_025B < 0)) {
    param_1->field_0257 = g_worldGrid.sizeX + -1 >> 1;
    param_1->field_025B = iVar1 + -1 >> 1;
  }
  return;
}

// 0057CB80 FUN_0057cb80
#line 4 "decomp/ST.exe/functions/0057CB80/decomp.c"
int __thiscall st::fn_0057CB80(void *this,undefined4 param_1,int param_2)

{
  uint uVar1;

  if ((STField<int>(this,0x267) != 0xe7) && (STField<int>(this,0x267) != 0xe9)) {
    uVar1 = STField<int>(this,0x1c) * 0x41c64e6d + 0x3039;
    STField<uint>(this,0x1c) = uVar1;
    return (uVar1 >> 0x10) % 0x15 + 0x1e + param_2;
  }
  return param_2;
}

// 0057CBF0 FUN_0057cbf0
#line 1 "decomp/ST.exe/functions/0057CBF0/decomp.c"

/* [STSwitchEnumApplier] Switch target param_1 uses
   /SubmarineTitans/Recovered/Enums/Global_sub_0057CBF0_param_1Enum. Cases:
   CASE_0=0;CASE_1=1;CASE_2=2;CASE_3=3 */

int __stdcall st::fn_0057CBF0(Global_sub_0057CBF0_param_1Enum param_1,int param_2)

{
  switch(param_1) {
  case CASE_0:
    return param_2 + 5;
  case CASE_1:
    return param_2 + 2;
  case CASE_2:
    return param_2 + 10;
  case CASE_3:
    param_2 = param_2 + 3;
  }
  return param_2;
}

// 0057CC60 CreateSTFish
#line 4 "decomp/ST.exe/functions/0057CC60/decomp.c"
/* [STUnclaimedCodeApplier] Exact function entry recovered from thunk_target.
   Evidence: P:007CA7A4>00401492

   [STObjectFactoryApplier] Central object factory for 0x0107 (ST_OBJECT_ST_FISH).
   Evidence: registry[16] at 007CA7A0 stores type 0x0107 and executable pointer 00401492; allocation
   size 619 uniquely matches /STFishC */

STFishC * __cdecl st::fn_0057CC60(void)

{
  STFishC *pSVar1;

  /* ST_CALLSITE[0057CC65]: CALL 0x006b04d0; direct=006B04D0 FUN_006b04d0; [STCallResultViewApplier] readability_validated; exact direct-call result=pointer:/STFishC; signature=__stdcall;pointer:/STFishC;/uint */
  pSVar1 = st::pointer_boundary_cast<STFishC *>(st::fn_006B04D0(0x26b));
  if (pSVar1 != nullptr) {
    pSVar1 = st::fn_0040538A(pSVar1);
    return pSVar1;
  }
  return nullptr;
}

// 0057CC90 FUN_0057cc90
#line 4 "decomp/ST.exe/functions/0057CC90/decomp.c"
/* [STSwitchEnumApplier] Switch target param_1 uses
   /SubmarineTitans/Recovered/Enums/Global_sub_0057CC90_param_1Enum. Cases:
   CASE_E7=231;CASE_E8=232;CASE_E9=233;CASE_EA=234;CASE_EB=235 */

undefined4 __thiscall st::fn_0057CC90(void *this,Global_sub_0057CC90_param_1Enum param_1,uint param_2)

{
  uint uVar1;
  int iVar2;
  int iVar3;

  uVar1 = 0xffffffff;
  iVar3 = 0;
  if (8 < param_2) {
    return 0xffffffff;
  }
  switch(param_1) {
  case CASE_E7:
  case CASE_E8:
  case CASE_E9:
    uVar1 = st::fn_00401EBA((void *)((int)this + 0x1d5),0xe,0,0xb,'\0');
    return uVar1;
  case CASE_EA:
    if (param_2 != 0) {
      iVar3 = (8 - param_2 >> 1) * 0xf;
    }
    iVar2 = iVar3 + 0xe;
    break;
  case CASE_EB:
    if (param_2 != 0) {
      iVar3 = (8 - param_2 >> 1) * 0x14;
    }
    iVar2 = iVar3 + 0x13;
    break;
  default:
    goto switchD_0057ccb8_default;
  }
  uVar1 = st::fn_00401EBA((void *)((int)this + 0x1d5),0xe,iVar3,iVar2,'\0');
switchD_0057ccb8_default:
  return uVar1;
}

// 0057D420 FUN_0057d420
#line 4 "decomp/ST.exe/functions/0057D420/decomp.c"
/* [STPrototypeApplier] Propagated parameter 0.
   Evidence: 0057D5F0 -> 0057D420 @ 0057D677; STFishC::sub_0057D5F0 this; stable alias ESI */

undefined4 __fastcall st::fn_0057D420(STFishC *param_1)

{
  STFishC_field_0267State SVar1;
  int uVar2;
  int iVar2;
  uint uVar3;
  int iVar4;
  int iVar5;
  int iVar6;
  int iVar7;
  byte bVar8;
  int *piVar9;
  int *piVar10;
  int *piVar11;
  short local_10 [2];
  short local_c [2];
  short local_8 [2];

  bVar8 = 6;
  SVar1 = param_1->field_0267;
  if ((SVar1 == CASE_E7) || (SVar1 == CASE_E8)) {
    bVar8 = 3;
  }
  else if (SVar1 == CASE_E9) {
    bVar8 = 4;
  }

  uVar2 = st::fn_006DB910((int)param_1->field_0047,(int)param_1->field_0049,(int)param_1->field_0235,
                       (int)param_1->field_0237);

  iVar2 = st::fn_006DB990(uVar2,8);
  uVar3 = param_1->field_001C * 0x41c64e6d + 0x3039;
  param_1->field_001C = uVar3;
  uVar3 = uVar3 >> 0x10;
  piVar11 = reinterpret_cast<int *>(local_8);
  piVar10 = reinterpret_cast<int *>(local_c);
  iVar6 = (int)param_1->field_0049;
  iVar7 = (int)param_1->field_0047;
  piVar9 = reinterpret_cast<int *>(local_10);
  iVar4 = (int)param_1->field_004B;

  iVar5 = st::fn_006ACF90(iVar7,iVar6,(int)param_1->field_0235,(int)param_1->field_0237);

  iVar2 = st::fn_0040244B(iVar2,(int)param_1->field_0239 - (int)param_1->field_004B,iVar5,iVar7,
                             iVar6,iVar4,piVar9,piVar10,piVar11,uVar3);
  if (iVar2 == 0) {
    st::fn_00405C90(param_1,bVar8);
    st::fn_00405105(param_1,bVar8 - 1);

    iVar2 = st::fn_00404318
                      (reinterpret_cast<RecoveredReceiver_004167A0 *>(param_1),param_1->field_0235,param_1->field_0237
                       ,param_1->field_0239);
    if (iVar2 != 0) {
      param_1->field_023F = 0x10;
      return 0;
    }
    return 1;
  }
  st::fn_00405C90(param_1,bVar8);
  st::fn_00405105(param_1,bVar8 - 1);

  iVar2 = st::fn_00404318
                    (reinterpret_cast<RecoveredReceiver_004167A0 *>(param_1),local_10[0],local_c[0],local_8[0]);
  if ((iVar2 != 0) &&

     (iVar2 = st::fn_00404318
                        (reinterpret_cast<RecoveredReceiver_004167A0 *>(param_1),param_1->field_0235,
                         param_1->field_0237,param_1->field_0239), iVar2 != 0)) {
    return 0;
  }
  return 1;
}

// 0057DF20 FUN_0057df20
#line 4 "decomp/ST.exe/functions/0057DF20/decomp.c"
undefined4 __cdecl
st::fn_0057DF20(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
            undefined4 param_5,undefined4 param_6)

{
  uint local_2c [5];
  uint local_18;
  uint local_14;
  uint local_10;
  uint local_c;
  uint local_8;
  memset(local_2c, 0, 0x28); /* compiler bulk-zero initialization */
  local_18 = param_1;
  local_8 = param_5;
  local_c = param_4;
  local_2c[1] = param_6;
  local_10 = param_3;
  local_2c[0] = 0x32;
  local_2c[2] = 0;
  local_2c[3] = 1;
  local_14 = param_2;
  /* ST_CALLSITE[0057DF85]: CALL dword ptr [EAX + 0x8] */
  g_playSystem_00802A38->vfunc_8(0x107,nullptr,reinterpret_cast<int *>(&param_6),(short)local_2c,0);
  return param_6;
}

// 0057F1A0 CreateSTDcResourc
#line 4 "decomp/ST.exe/functions/0057F1A0/decomp.c"
/* [STUnclaimedCodeApplier] Exact function entry recovered from thunk_target.
   Evidence: P:007CA7B4>00405BB9

   [STObjectFactoryApplier] Central object factory for 0x010B (ST_OBJECT_ST_DC_RESOURC).
   Evidence: registry[18] at 007CA7B0 stores type 0x010B and executable pointer 00405BB9; allocation
   size 631 uniquely matches /STDcResourcC */

STDcResourcC * __cdecl st::fn_0057F1A0(void)

{
  STDcResourcC *pSVar1;

  /* ST_CALLSITE[0057F1A5]: CALL 0x006b04d0; direct=006B04D0 FUN_006b04d0; [STCallResultViewApplier] readability_validated; exact direct-call result=pointer:/STDcResourcC; signature=__stdcall;pointer:/STDcResourcC;/uint */
  pSVar1 = st::pointer_boundary_cast<STDcResourcC *>(st::fn_006B04D0(0x277));
  if (pSVar1 != nullptr) {
    pSVar1 = st::fn_00405704(pSVar1);
    return pSVar1;
  }
  return nullptr;
}

// 0057F240 FUN_0057f240
#line 1 "decomp/ST.exe/functions/0057F240/decomp.c"

/* [STAbiConsistencyApplier] full_eax_return target=return:-1: return=/int Evidence: all observed
   callers consume full EAX (3), none consume AL/AX, and every RET path defines full EAX; generic
   void/unsized transport requires at least two callers; sites=0057F2E0 @ 0057F2F7 -> read as EAX on
   every CFG path | 0057F470 @ 0057F487 -> read as EAX on every CFG path | 0057F530 @ 0057F53F ->
   read as EAX; remaining paths kill EAX */

int __stdcall st::fn_0057F240(int param_1,int param_2)

{
  uint uVar1;

  uVar1 = 0;
  if (param_1 == 0xdd) {
    if (param_2 < 0x1389) {
      return 2;
    }
    uVar1 = st::storage_bit_cast<uint>(static_cast<uint32_t>(param_2 < 0x2711));
  }
  else {
    if (param_1 == 0xde) {
      if (param_2 < 0x2711) {
        return 2;
      }
      return st::storage_bit_cast<uint>(static_cast<uint32_t>(param_2 < 0x9c41));
    }
    if (param_1 == 0xe0) {
      if (param_2 < 1) {
        return 2;
      }
      return st::storage_bit_cast<uint>(static_cast<uint32_t>(param_2 < 0x4e21));
    }
  }
  return uVar1;
}

// 0057F530 FUN_0057f530
#line 4 "decomp/ST.exe/functions/0057F530/decomp.c"
/* [STPrototypeApplier] Propagated return.
   Evidence: 0057F530 returns data at 007CB0A4 @ 0057F553 | 0057F530 returns data at 007CB0A4 @
   0057F567 */

char * __thiscall st::fn_0057F530(void *this,int param_1)

{
  int iVar1;


  iVar1 = st::fn_004019FB(0xe0,STField<int>(this,0x259));
  if (((param_1 == 0) && (0 < iVar1)) && (iVar1 < 5)) {
    return (&PTR_s_term0_007cb0a4)[iVar1];
  }
  return PTR_s_term0_007cb0a4;
}
