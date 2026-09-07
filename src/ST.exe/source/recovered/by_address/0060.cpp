#include "st/generated.hpp"
// Generated translation unit: source/recovered/by_address/0060.cpp

// 00600110 FUN_00600110
#line 4 "decomp/ST.exe/functions/00600110/decomp.c"
/* [STPrototypeApplier] Propagated parameter 3.
   Evidence: 00600110 -> 00568DD0 @ 00600196

   [STReturnSemanticsApplier] ignored_eax_void.
   Evidence: all observed direct callers ignore the return register (ignored=2, used=0, unknown=0),
   and decompilation contains no value return */

void __thiscall st::fn_00600110(void *this,int param_1,int param_2,int soundId)

{
  short sVar1;
  SoundPosition local_10;

  sVar1 = (short)(param_1 >> 0x1f);
  if (param_1 < 0) {
    local_10.x = (short)(((short)(param_1 / 0xc9) + sVar1) -
                        (short)((longlong)param_1 * 0x28c1979 >> 0x3f)) + -1;
  }
  else {
    local_10.x = (short)(((short)(param_1 / 0xc9) + sVar1) -
                             (short)((longlong)param_1 * 0x28c1979 >> 0x3f));
  }
  sVar1 = (short)(param_2 >> 0x1f);
  if (param_2 < 0) {
    local_10.y = (short)(((short)(param_2 / 0xc9) + sVar1) -
                        (short)((longlong)param_2 * 0x28c1979 >> 0x3f)) + -1;
  }
  else {
    local_10.y = (short)(((short)(param_2 / 0xc9) + sVar1) -
                             (short)((longlong)param_2 * 0x28c1979 >> 0x3f));
  }
  local_10.unknown = STField<int>(this,0x18);
  /* ST_CALLSITE[00600196]: CALL 0x00404bd8; direct=00404BD8 SoundClassTy::PlaySound */
  st::fn_00404BD8(reinterpret_cast<SoundClassTy *>(&g_sound),SOUND_MODE_2,nullptr,soundId,&local_10,0);
  return;
}

// 006001E0 FUN_006001e0
#line 4 "decomp/ST.exe/functions/006001E0/decomp.c"
uint __thiscall st::fn_006001E0(void *this,int param_1)

{
  short *psVar1;
  int iVar2;
  int iVar3;
  uint uVar4;
  int iVar5;
  uint local_18;
  ushort local_14 [2];
  ushort local_10 [2];
  ushort local_c [2];
  short local_8;
  short local_6;

  uVar4 = 0;
  iVar5 = param_1 * 0x52;
  *(undefined2 *)(iVar5 + STField<int>(this,0x233) + 0x12) =
       *(undefined2 *)(iVar5 + 6 + STField<int>(this,0x233));
  *(undefined2 *)(iVar5 + STField<int>(this,0x233) + 0x14) =
       *(undefined2 *)(iVar5 + 8 + STField<int>(this,0x233));
  *(undefined2 *)(iVar5 + STField<int>(this,0x233) + 0x16) =
       *(undefined2 *)(iVar5 + 10 + STField<int>(this,0x233));
  if (((g_playSystem_00802A38->field_00E4 & 1) == 0) &&
     (iVar3 = STField<int>(this,0x233) + iVar5,
     0x31 < (int)STField<short>(iVar3,0x4) - (int)STField<short>(iVar3,0xA))) {
    /* ST_CALLSITE[00600278]: CALL 0x00401433; direct=00401433 TraksClassTy::TraksCreate */
    st::fn_00401433
              (g_traksClass_00802A7C,1,1,0,(int)STField<short>(iVar3,0x12),
               (int)STField<short>(iVar3,0x14),(int)STField<short>(iVar3,0x16),0,0,0,0,0,0,-1,0,0);
  }
  iVar3 = STField<int>(this,0x233);
  psVar1 = (short *)(iVar5 + iVar3);
  iVar2 = *(int *)(iVar5 + 0x4a + iVar3);
  if (iVar2 < *(int *)(iVar5 + 0x46 + iVar3)) {
    psVar1[3] = *(short *)(*(int *)(psVar1 + 0x27) + iVar2 * 6);
    iVar3 = STField<int>(this,0x233) + iVar5;
    STField<undefined2>(iVar3,0x8) =
         *(undefined2 *)(STField<int>(iVar3,0x4E) + 2 + STField<int>(iVar3,0x4A) * 6);
    iVar3 = STField<int>(this,0x233);
    *(undefined2 *)(iVar5 + iVar3 + 10) =
         *(undefined2 *)(*(int *)(iVar5 + 0x4e + iVar3) + 4 + *(int *)(iVar5 + 0x4a + iVar3) * 6);
  }
  else {

    iVar3 = st::fn_00403328(psVar1,g_playSystem_00802A38->field_00E4,reinterpret_cast<int *>(local_c),
                               reinterpret_cast<int *>(local_10),reinterpret_cast<int *>(local_14));
    if (iVar3 == 0) goto LAB_0060033c;
    *(undefined2 *)(iVar5 + 6 + STField<int>(this,0x233)) = local_c[0];
    *(undefined2 *)(iVar5 + 8 + STField<int>(this,0x233)) = local_10[0];
    *(undefined2 *)(iVar5 + 10 + STField<int>(this,0x233)) = local_14[0];
  }
  *(int *)(iVar5 + 0x4a + STField<int>(this,0x233)) =
       *(int *)(iVar5 + 0x4a + STField<int>(this,0x233)) + 1;
LAB_0060033c:
  iVar3 = STField<int>(this,0x233) + iVar5;
  if ((99 < (int)STField<short>(iVar3,0x4) - (int)STField<short>(iVar3,0xA)) &&

     (uVar4 = st::fn_00404516
                        ((RecoveredReceiver_00601500 *)((int)this + 0x1d5),
                         (int)STField<short>(iVar3,0x6),(int)STField<short>(iVar3,0x8),
                         (int)STField<short>(iVar3,0xA),(int)STField<short>(iVar3,0x12),
                         (int)STField<short>(iVar3,0x14),(int)STField<short>(iVar3,0x16),
                         STField<int>(this,0x20a),STField<int>(this,0x22a),
                         STField<int>(this,0x220),STField<ushort>(this,0x224),0xa9,0,0),
     uVar4 != 0)) {
    if (uVar4 == 1) {
      *(undefined2 *)(iVar5 + 6 + STField<int>(this,0x233)) = STField<undefined2>(this,0x1f5);
      *(undefined2 *)(iVar5 + 8 + STField<int>(this,0x233)) = STField<undefined2>(this,0x1f9);
      *(undefined2 *)(iVar5 + 10 + STField<int>(this,0x233)) = STField<undefined2>(this,0x1fd);
      STField<undefined4>(this,0x1e9) = 0;
      return 1;
    }
    if (uVar4 != 5) {
      if (uVar4 != 2) {
        return uVar4;
      }
      if ((STField<int *>(this,0x1e9) != nullptr) &&
         /* ST_CALLSITE[00600435]: CALL dword ptr [EAX + 0xe0]; [STIndirectCallsiteApplier] exact slot 0xE0; mode=structural-presentation; signature=__thiscall;/undefined4;pointer:/void;/undefined4;/undefined4;/undefined4;/undefined4;/undefined4 */
         (iVar3 = STStructuralVirtualCall<undefined4>(STField<int *>(this,0x1e9), 0xE0, STField<undefined4>(this,0x1ed), (int)&param_1 + 2, &local_6, &local_8, &local_18), iVar3 == 0)) {
        STField<int>(this,0x1f5) = (int)STPiece<2,2>(param_1);
        STField<int>(this,0x1f9) = (int)local_6;
        STField<int>(this,0x1fd) = (int)local_8;
        *(undefined2 *)(iVar5 + 6 + STField<int>(this,0x233)) =
             STField<undefined2>(this,0x1f5);
        *(undefined2 *)(iVar5 + 8 + STField<int>(this,0x233)) =
             STField<undefined2>(this,0x1f9);
        *(undefined2 *)(iVar5 + 10 + STField<int>(this,0x233)) =
             STField<undefined2>(this,0x1fd);
        STField<undefined4>(this,0x1f1) = local_18;
        return 2;
      }
    }

    st::fn_00403C10(static_cast<RecoveredRecord_005FD6A0_EC193285 *>(this));
  }
  return uVar4;
}

// 00600580 FUN_00600580
#line 4 "decomp/ST.exe/functions/00600580/decomp.c"
/* [STAbiConsistencyApplier] stack_parameter_scalar_role target=parameter:6: parameter=/int
   Evidence: generic pointer has a scalar-only incoming lifetime before its first slot overwrite:
   frame_offset=0x1c, direct_reads=1, scalar_operations=8, signed_comparisons=1, unsigned_bounds=0,
   pointer_dereferences=0, slot_reused=false; sites=00600665 incoming load: MOV EDX,dword ptr [EBP +
   0x1c] | 00600671 scalar operation: IMUL EDX | 00600673 scalar operation: SAR EDX,0x6 | 00600678
   scalar operation: SHR EAX,0x1f | 0060067B scalar operation: ADD EDX,EAX | 00600682 scalar
   operation: IMUL EDX | 00600684 scalar operation: SAR EDX,0x6 | 00600689 scalar operation: SHR
   EAX,0x1f | 0060068C scalar operation: ADD EDX,EAX */

undefined4
__stdcall st::fn_00600580(int param_1,int param_2,int param_3,int param_4,int param_5,int param_6,int param_7,
            undefined4 *param_8,undefined4 *param_9)

{
  short sVar1;
  int iVar2;
  int iVar4;
  int iVar3;
  int iVar5;
  int iVar6;
  uint uVar7;
  int iVar8;

  param_1 = STBiasedDiv16(param_1, 0xc9); /* exact signed 16-bit grid-index division */
  iVar5 = STBiasedDiv16(param_2, 0xc9); /* exact signed 16-bit grid-index division */
  iVar6 = STBiasedDiv16(param_3, 200); /* exact signed 16-bit grid-index division */
  iVar8 = STBiasedDiv16(param_4, 0xc9); /* exact signed 16-bit grid-index division */
  iVar3 = STBiasedDiv16(param_5, 0xc9); /* exact signed 16-bit grid-index division */
  iVar2 = STBiasedDiv16(param_6, 200); /* exact signed 16-bit grid-index division */
  uVar7 = iVar6 - iVar2;
  if ((int)uVar7 < 1) {
    if (iVar2 == 4) {
      *(undefined4 *)param_7 = 0xffffffff;
      *param_8 = 0xffffffff;
      *param_9 = 0xffffffff;
    }
  }
  else {
    iVar4 = st::fn_006ACFD0(iVar8,iVar3,param_1,iVar5);
    if (iVar4 < st::storage_bit_cast<int>(static_cast<uint32_t>((uVar7 ^ (int)uVar7 >> 0x1f) - ((int)uVar7 >> 0x1f)))) {
      return 1;
    }
  }
  return 0;
}

// 00600750 FUN_00600750
#line 4 "decomp/ST.exe/functions/00600750/decomp.c"
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4 __fastcall st::fn_00600750(RecoveredRecordView_00600750_34156DAE *param_1)

{
  short sVar1;
  STT3DSprC *pSVar2;
  VisibleClassTy *pVVar3;
  int iVar4;
  uint uVar8;
  int iVar5;
  int iVar6;
  uint uVar7;
  int iVar8;
  uint uVar9;
  uint uVar10;
  uint uVar11;
  int local_2c;
  uint local_28;
  int local_24;
  int local_20;
  int local_1c;
  int local_18;
  uint local_14;
  uint local_10;
  STT3DSprC *local_c;
  int local_8;

  local_18 = 0;
  local_8 = 0;
  if (0 < param_1->field_0226) {
    do {
      iVar6 = local_8;
      iVar8 = local_8 * 0x52;
      iVar5 = iVar8 + param_1->field_0233;
      local_c = (STT3DSprC *)iVar8;
      switch(*(undefined4 *)(iVar8 + 0x39 + param_1->field_0233)) {
      case 1:

        uVar8 = st::fn_00404F75(param_1,local_8);
        pVVar3 = g_visibleClass_00802A88;
        if (uVar8 == 0) {
          if (param_1->field_0232 != '\0') {
            local_c = *(STT3DSprC **)(iVar8 + 0x42 + param_1->field_0233);
            iVar5 = iVar8 + param_1->field_0233;
            if (g_visibleClass_00802A88 != nullptr) {
              sVar1 = STField<short>(iVar5,0xA);
              if (sVar1 < 0) {
                local_10 = (short)((sVar1 / 200 + (sVar1 >> 0xf)) -
                                       (short)((longlong)(int)sVar1 * 0x51eb851f >> 0x3f)) - 1;
              }
              else {
                local_10 = (uint)(short)((sVar1 / 200 + (sVar1 >> 0xf)) -
                                        (short)((longlong)(int)sVar1 * 0x51eb851f >> 0x3f));
              }
              sVar1 = STField<short>(iVar5,0x8);
              iVar6 = STBiasedDiv16(sVar1, 0xc9); /* exact signed 16-bit grid-index division */
              sVar1 = STField<short>(iVar5,0x6);
              iVar5 = STBiasedDiv16(sVar1, 0xc9); /* exact signed 16-bit grid-index division */
              if ((((DAT_0080874d == -1) || (g_visibleClass_00802A88->field_00F8 == 0)) ||
                  /* ST_CALLSITE[00600A26]: CALL 0x00403f53; direct=00403F53 VisibleClassTy::sub_00558C00 */
                  (((st::fn_00403F53
                               (g_visibleClass_00802A88,g_visibleClass_00802A88->field_010C,iVar5,
                                iVar6,&local_1c,&local_24), (int)local_10 < 0 ||
                    ((4 < (int)local_10 || (local_1c < 0)))) || (pVVar3->field_0030 <= local_1c))))
                 || ((((iVar5 = local_24 + g_centeredOffsets5[local_10], iVar5 < 0 ||
                       (pVVar3->field_0034 <= iVar5)) || (pVVar3->field_004C == nullptr)) ||
                     (pVVar3->field_004C[iVar5 * pVVar3->field_0030 + local_1c] != 0)))) {
                if (*(char *)(iVar8 + 0x41 + param_1->field_0233) == '\0') {
                  st::fn_00402982(local_c,0);
                  *(undefined1 *)(iVar8 + 0x41 + param_1->field_0233) = 1;
                }
              }
              else if (*(char *)(iVar8 + 0x41 + param_1->field_0233) != '\0') {
                /* ST_CALLSITE[00600AAC]: CALL 0x00403d0f; direct=00403D0F STT3DSprC::sub_004AD430 */
                st::fn_00403D0F(local_c);
                *(undefined1 *)(iVar8 + 0x41 + param_1->field_0233) = 0;
              }
            }
            iVar8 = param_1->field_0233 + iVar8;
            local_14 = (uint)STField<short>(iVar8,0x6);
            /* ST_CALLSITE[00600B1B]: CALL 0x004045d9; direct=004045D9 STT3DSprC::sub_004AD3C0 */
            st::fn_004045D9
                      (local_c,(float)(int)local_14 * _DAT_007904f8 * _DAT_007904f0,
                       (float)(int)STField<short>(iVar8,0x8) * _DAT_007904f8 * _DAT_007904f0,
                       (float)(int)STField<short>(iVar8,0xA) * _DAT_007904f8 * _DAT_007904f0 +
                       _DAT_007904fc);
          }
        }
        else {
          *(undefined4 *)(iVar8 + 0x39 + param_1->field_0233) = 3;
          if ((param_1->field_0232 == '\0') ||

             (iVar5 = st::fn_00403E27(reinterpret_cast<RecoveredReceiver_005FDB50 *>(param_1),1,iVar6), iVar5 != 0)
             ) {
LAB_00600928:

            st::fn_004035A8(param_1,iVar6);
          }
          else {
            sVar1 = *(short *)(iVar8 + 8 + param_1->field_0233);
            iVar8 = iVar8 + param_1->field_0233;
            pSVar2 = *(STT3DSprC **)(iVar8 + 0x42);
            iVar5 = STBiasedDiv16(sVar1, 0xc9); /* exact signed 16-bit grid-index division */
            sVar1 = STField<short>(iVar8,0x6);
            iVar8 = STBiasedDiv16(sVar1, 0xc9); /* exact signed 16-bit grid-index division */
            st::fn_00404610(param_1,iVar8,iVar5,0x460);
            iVar5 = param_1->field_01E9;
            if (iVar5 != 0) {
              if (param_1->field_01F1 == 0) {
                st::fn_006EA460
                          (g_sT3DSMAPContext_00807598,pSVar2->field_0018,STField<int>(iVar5,0x1ED));
              }
              else {
                st::fn_006EA3E0
                          (g_sT3DSMAPContext_00807598,pSVar2->field_0018,STField<int>(iVar5,0x1ED));
              }
            }
            uVar11 = 0x53;
            uVar10 = 0x5a;
            iVar5 = 1;

            uVar9 = st::fn_004052CC(pSVar2);

            st::fn_006EA4E0
                      (g_sT3DSMAPContext_00807598,uVar9,iVar5,uVar10,uVar11);
          }
        }
        break;
      case 2:
        if (((STField<uint>(iVar5,0x3D) <= g_playSystem_00802A38->field_00E4) &&

            (iVar4 = st::fn_00403751(param_1,local_8,3,param_1->field_022E), -1 < iVar4)) &&

           (iVar5 = st::fn_004028CE(param_1,local_8,iVar4), iVar6 = local_8, iVar5 != 0)) {

          iVar5 = st::fn_00403E27(reinterpret_cast<RecoveredReceiver_005FDB50 *>(param_1),0,local_8);
          if (iVar5 != 0) goto LAB_00600928;
          *(undefined4 *)(iVar8 + 0x39 + param_1->field_0233) = 1;
        }
        break;
      case 3:
        if (param_1->field_0232 == '\0') {

          st::fn_004035A8(param_1,local_8);
        }
        else {
          pSVar2 = *(STT3DSprC **)(iVar5 + 0x42);

          local_14 = st::fn_004042AF(pSVar2,'\r');

          local_28 = st::fn_004042AF(pSVar2,'\x0e');
          if (0x15 < (int)local_14) {
            if (local_14 == 0x16) {
              /* ST_CALLSITE[00600B6C]: CALL 0x00405240; direct=00405240 STT3DSprC::StartShow */
              st::fn_00405240(pSVar2,0xf,g_playSystem_00802A38->field_00E4);
            }

            local_10 = st::fn_004042AF(pSVar2,'\x0f');
            /* ST_CALLSITE[00600B81]: CALL 0x004030bc; direct=004030BC STT3DSprC::ShowCurFase */
            st::fn_004030BC(pSVar2,'\x0f');
            /* ST_CALLSITE[00600B8A]: CALL 0x004022ac; direct=004022AC STT3DSprC::sub_004ACD30 */
            iVar5 = st::fn_004022AC(pSVar2,'\x0f');
            if ((int)local_10 < iVar5) {
              local_10 = local_10 + 1;
            }
            /* ST_CALLSITE[00600BA4]: CALL 0x00401064; direct=00401064 STT3DSprC::SetCurFase */
            st::fn_00401064(pSVar2,'\x0f',local_10);
          }
          if (*(char *)(iVar8 + 0x28 + param_1->field_0233) != '\0') {
            /* ST_CALLSITE[00600BBB]: CALL 0x004022ac; direct=004022AC STT3DSprC::sub_004ACD30 */
            iVar5 = st::fn_004022AC(pSVar2,'\x0e');

            iVar8 = st::fn_004042AF(pSVar2,'\x0e');
            if (iVar5 + -1 == iVar8) {
              /* ST_CALLSITE[00600BD4]: CALL 0x00404264; direct=00404264 STT3DSprC::StopShow */
              st::fn_00404264(pSVar2,0xe);
            }
          }
          /* ST_CALLSITE[00600BDD]: CALL 0x004022ac; direct=004022AC STT3DSprC::sub_004ACD30 */
          iVar5 = st::fn_004022AC(pSVar2,'\r');

          iVar8 = st::fn_004042AF(pSVar2,'\r');
          if (iVar5 + -1 == iVar8) {
            /* ST_CALLSITE[00600BF6]: CALL 0x00404264; direct=00404264 STT3DSprC::StopShow */
            st::fn_00404264(pSVar2,0xd);
          }
          /* ST_CALLSITE[00600BFF]: CALL 0x004022ac; direct=004022AC STT3DSprC::sub_004ACD30 */
          iVar5 = st::fn_004022AC(pSVar2,'\x0f');

          iVar8 = st::fn_004042AF(pSVar2,'\x0f');
          if (iVar5 + -1 == iVar8) {
            *(undefined4 *)((int)local_c + 0x39 + param_1->field_0233) = 4;
          }
          /* ST_CALLSITE[00600C29]: CALL 0x004022ac; direct=004022AC STT3DSprC::sub_004ACD30 */
          iVar5 = st::fn_004022AC(pSVar2,'\r');
          uVar9 = local_14;
          if ((int)local_14 < iVar5) {
            uVar9 = local_14 + 1;
          }
          /* ST_CALLSITE[00600C3A]: CALL 0x004022ac; direct=004022AC STT3DSprC::sub_004ACD30 */
          iVar5 = st::fn_004022AC(pSVar2,'\x0e');
          uVar7 = local_28;
          if ((int)local_28 < iVar5) {
            uVar7 = local_28 + 1;
          }
          /* ST_CALLSITE[00600C4C]: CALL 0x00401064; direct=00401064 STT3DSprC::SetCurFase */
          st::fn_00401064(pSVar2,'\x0e',uVar7);
          /* ST_CALLSITE[00600C55]: CALL 0x004030bc; direct=004030BC STT3DSprC::ShowCurFase */
          st::fn_004030BC(pSVar2,'\x0e');
          /* ST_CALLSITE[00600C5F]: CALL 0x00401064; direct=00401064 STT3DSprC::SetCurFase */
          st::fn_00401064(pSVar2,'\r',uVar9);
          /* ST_CALLSITE[00600C68]: CALL 0x004030bc; direct=004030BC STT3DSprC::ShowCurFase */
          st::fn_004030BC(pSVar2,'\r');
          iVar5 = (int)local_c + param_1->field_0233;
          local_28 = (uint)STField<short>(iVar5,0x6);
          /* ST_CALLSITE[00600CD0]: CALL 0x004045d9; direct=004045D9 STT3DSprC::sub_004AD3C0 */
          st::fn_004045D9
                    (pSVar2,(float)(int)local_28 * _DAT_007904f8 * _DAT_007904f0,
                     (float)(int)STField<short>(iVar5,0x8) * _DAT_007904f8 * _DAT_007904f0,
                     (float)(int)*(short *)((int)local_c + 10 + param_1->field_0233) * _DAT_007904f8
                     * _DAT_007904f0 + _DAT_007904fc);
          pVVar3 = g_visibleClass_00802A88;
          if (g_visibleClass_00802A88 != nullptr) {
            sVar1 = *(short *)((int)local_c + 10 + param_1->field_0233);
            iVar5 = (int)local_c + param_1->field_0233;
            if (sVar1 < 0) {
              local_10 = (short)((sVar1 / 200 + (sVar1 >> 0xf)) -
                                     (short)((longlong)(int)sVar1 * 0x51eb851f >> 0x3f)) - 1;
            }
            else {
              local_10 = (uint)(short)((sVar1 / 200 + (sVar1 >> 0xf)) -
                                      (short)((longlong)(int)sVar1 * 0x51eb851f >> 0x3f));
            }
            sVar1 = STField<short>(iVar5,0x8);
            iVar8 = STBiasedDiv16(sVar1, 0xc9); /* exact signed 16-bit grid-index division */
            sVar1 = STField<short>(iVar5,0x6);
            iVar5 = STBiasedDiv16(sVar1, 0xc9); /* exact signed 16-bit grid-index division */
            if (((((DAT_0080874d == -1) || (g_visibleClass_00802A88->field_00F8 == 0)) ||
                 /* ST_CALLSITE[00600DB5]: CALL 0x00403f53; direct=00403F53 VisibleClassTy::sub_00558C00 */
                 (st::fn_00403F53
                            (g_visibleClass_00802A88,g_visibleClass_00802A88->field_010C,iVar5,iVar8
                             ,&local_20,&local_2c), (int)local_10 < 0)) ||
                (((4 < (int)local_10 || (local_20 < 0)) ||
                 ((pVVar3->field_0030 <= local_20 ||
                  ((iVar5 = g_centeredOffsets5[local_10] + local_2c, iVar5 < 0 ||
                   (pVVar3->field_0034 <= iVar5)))))))) ||
               ((pVVar3->field_004C == nullptr ||
                (pVVar3->field_004C[local_20 + iVar5 * pVVar3->field_0030] != 0)))) {
              /* ST_PSEUDO[raw_pointer_offset]: candidate structure field after proof; otherwise retain buffer arithmetic */
              if (*(char *)((int)local_c + 0x41 + param_1->field_0233) == '\0') {
                st::fn_00402982(pSVar2,0);
                *(undefined1 *)((int)local_c + 0x41 + param_1->field_0233) = 1;
              }
            }
            /* ST_PSEUDO[raw_pointer_offset]: candidate structure field after proof; otherwise retain buffer arithmetic */
            else if (*(char *)((int)local_c + 0x41 + param_1->field_0233) != '\0') {
              /* ST_CALLSITE[00600E43]: CALL 0x00403d0f; direct=00403D0F STT3DSprC::sub_004AD430 */
              st::fn_00403D0F(pSVar2);
              *(undefined1 *)((int)local_c + 0x41 + param_1->field_0233) = 0;
            }
          }
        }
        break;
      case 4:

        st::fn_004035A8(param_1,local_8);
        break;
      case 5:
        local_18 = local_18 + 1;
      }
      local_8 = local_8 + 1;
    } while (local_8 < param_1->field_0226);
  }
  if (local_18 != param_1->field_0226) {
    return 0;
  }
  return 1;
}

// 006010A0 FUN_006010a0
#line 4 "decomp/ST.exe/functions/006010A0/decomp.c"
int __thiscall st::fn_006010A0(void *this,undefined4 *param_1)

{
  uint uVar1;
  int iVar2;
  int iVar5;
  void *pvVar3;
  byte *puVar4;
  int iVar6;
  int iVar7;
  uint uVar8;
  uint uVar9;
  byte *puVar10;
  uint *puVar11;
  int local_10;
  int local_c;
  int local_8;

  puVar10 = reinterpret_cast<byte *>((param_1));
  puVar4 = (byte *)((int)this + 0x206);
  for (iVar6 = 0xf; iVar6 != 0; iVar6 = iVar6 + -1) {
    *puVar4 = *puVar10;
    puVar10 = reinterpret_cast<byte *>((puVar10 + 1));
    puVar4 = reinterpret_cast<byte *>((puVar4 + 1));
  }
  *(undefined1 *)puVar4 = *(undefined1 *)puVar10;
  local_8 = 0;

  if (((STField<int>(this,0x233) != 0) && (iVar5 = st::fn_0040227F(static_cast<RecoveredRecordView_005FD850_C5173AC4 *>(this)), -1 < iVar5)) &&
     (local_10 = 0, 0 < STField<int>(this,0x226))) {
    local_c = 0;
    do {
      /* ST_PSEUDO[raw_pointer_offset]: candidate structure field after proof; otherwise retain buffer arithmetic */
      iVar6 = *(int *)((int)param_1 + local_8 + 0x3d);
      puVar10 = (byte *)((int)param_1 + local_8 + 0x41);
      /* ST_PSEUDO[raw_pointer_offset]: candidate structure field after proof; otherwise retain buffer arithmetic */
      uVar1 = *(undefined4 *)(local_c + 0x42 + STField<int>(this,0x233));
      puVar4 = reinterpret_cast<byte *>((puVar10));
      puVar11 = (undefined4 *)(local_c + STField<int>(this,0x233));
      for (iVar7 = 0x14; iVar7 != 0; iVar7 = iVar7 + -1) {
        *puVar11 = *puVar4;
        puVar4 = reinterpret_cast<byte *>((puVar4 + 1));
        puVar11 = puVar11 + 1;
      }
      *(undefined2 *)puVar11 = *(undefined2 *)puVar4;
      *(undefined4 *)(local_c + 0x42 + STField<int>(this,0x233)) = uVar1;
      /* ST_PSEUDO[raw_pointer_offset]: candidate structure field after proof; otherwise retain buffer arithmetic */
      iVar2 = *(int *)(local_c + 0x39 + STField<int>(this,0x233));
      iVar7 = local_c + STField<int>(this,0x233);
      if ((iVar2 == 3) || (iVar2 == 4)) {
        STField<undefined4>(iVar7,0x4E) = 0;
        *(undefined4 *)(local_c + 0x46 + STField<int>(this,0x233)) = 0;
        *(undefined4 *)(local_c + 0x39 + STField<int>(this,0x233)) = 5;
        *(undefined4 *)(local_c + 0x42 + STField<int>(this,0x233)) = 0;
      }
      else {
        iVar7 = STField<int>(iVar7,0x46);
        if (iVar7 != 0) {

          pvVar3 = st::fn_006AAC70(iVar7 * 6);
          *(void **)(local_c + 0x4e + STField<int>(this,0x233)) = pvVar3;
          iVar7 = STField<int>(this,0x233) + local_c;
          uVar8 = STField<int>(iVar7,0x46) * 6;
          puVar10 = (byte *)((int)puVar10 + 0x52);
          puVar4 = reinterpret_cast<byte *>((*(undefined4 **)(iVar7 + 0x4e)));
          memmove(puVar4, puVar10, uVar8); /* compiler REP MOVS byte copy */
        }
      }
      local_8 = local_8 + iVar6;
      local_10 = local_10 + 1;
      local_c = local_c + 0x52;
    } while (local_10 < STField<int>(this,0x226));
  }
  if (STField<int>(this,0x237) == 0) {
    return local_8 + 0x41;
  }
  uVar9 = STField<int>(this,0x237) * 0x18;

  puVar4 = reinterpret_cast<byte *>((st::fn_006AAC70(uVar9)));
  STField<undefined4 *>(this,0x23b) = reinterpret_cast<undefined4 *>(puVar4);
  puVar10 = (byte *)(local_8 + 0x41 + (int)param_1);
  for (iVar6 = (STField<int>(this,0x237) * 3 & 0x1fffffffU) << 1; iVar6 != 0; iVar6 = iVar6 + -1)
  {
    *puVar4 = *puVar10;
    puVar10 = reinterpret_cast<byte *>((puVar10 + 1));
    puVar4 = reinterpret_cast<byte *>((puVar4 + 1));
  }
  for (iVar6 = 0; iVar6 != 0; iVar6 = iVar6 + -1) {
    *(undefined1 *)puVar4 = *(undefined1 *)puVar10;
    puVar10 = (byte *)((int)puVar10 + 1);
    puVar4 = (byte *)((int)puVar4 + 1);
  }
  uVar8 = STField<int>(this,0x237) * 4;

  pvVar3 = st::fn_006AAC70(uVar8);
  STField<void *>(this,0x23f) = pvVar3;
  return local_8 + 0x41 + uVar9 + uVar8;
}

// 006012D0 FUN_006012d0
#line 4 "decomp/ST.exe/functions/006012D0/decomp.c"
undefined4 * __thiscall st::fn_006012D0(void *this,int *param_1)

{
  int iVar1;
  int iVar2;
  int iVar3;
  int iVar4;
  uint uVar5;
  byte *puVar7;
  int iVar8;
  byte *puVar9;
  uint *puVar10;
  int local_18;
  int local_14;
  int local_10;
  undefined4 *local_c;
  int local_8;

  local_10 = 0;
  local_c = (undefined4 *)st::fn_006AAC70(0x3d);
  STField<undefined4>(this,0x212) = 2;
  puVar7 = (byte *)((int)this + 0x206);
  puVar9 = reinterpret_cast<byte *>((local_c));
  for (iVar3 = 0xf; iVar3 != 0; iVar3 = iVar3 + -1) {
    *puVar9 = *puVar7;
    puVar7 = reinterpret_cast<byte *>((puVar7 + 1));
    puVar9 = reinterpret_cast<byte *>((puVar9 + 1));
  }
  *(undefined1 *)puVar9 = *(undefined1 *)puVar7;
  iVar4 = STField<int>(this,0x233);
  iVar3 = 0;
  local_8 = 0;
  if ((iVar4 != 0) && (iVar2 = 0, 0 < STField<int>(this,0x226))) {
    iVar8 = 0;
    do {
      if (*(int *)(iVar8 + 0x4e + iVar4) == 0) {
        *(undefined4 *)(iVar8 + 0x46 + iVar4) = 0;
      }
      iVar4 = STField<int>(this,0x233);
      iVar2 = iVar2 + 1;
      iVar1 = iVar8 + 0x46;
      iVar8 = iVar8 + 0x52;
      iVar3 = iVar3 + 0x56 + *(int *)(iVar1 + iVar4) * 6;
      local_8 = iVar3;
    } while (iVar2 < STField<int>(this,0x226));
  }
  if (STField<int>(this,0x237) != 0) {
    local_10 = STField<int>(this,0x237) * 0x1c + 4;
  }
  if (local_8 + local_10 != 0) {
    local_c = (undefined4 *)st::fn_006ACF50(local_c,local_8 + 0x3d + local_10);
    iVar3 = 0;
    local_14 = 0;
    local_18 = 0;
    if (0 < STField<int>(this,0x226)) {
      do {
        iVar4 = *(int *)(STField<int>(this,0x233) + 0x46 + iVar3) * 6 + 0x56;
        *(int *)((int)local_c + local_14 + 0x3d) = iVar4;
        puVar7 = (byte *)((int)local_c + local_14 + 0x41);
        puVar9 = (byte *)(STField<int>(this,0x233) + iVar3);
        puVar10 = reinterpret_cast<uint *>(puVar7);
        for (iVar2 = 0x14; iVar2 != 0; iVar2 = iVar2 + -1) {
          *puVar10 = *puVar9;
          puVar9 = reinterpret_cast<byte *>((puVar9 + 1));
          puVar10 = puVar10 + 1;
        }
        *(undefined2 *)puVar10 = *(undefined2 *)puVar9;
        iVar2 = STField<int>(this,0x233) + iVar3;
        puVar9 = reinterpret_cast<byte *>((*(undefined4 **)(iVar2 + 0x4e)));
        if (puVar9 != nullptr) {
          uVar5 = STField<int>(iVar2,0x46) * 6;
          puVar7 = (byte *)((int)puVar7 + 0x52);
          memmove(puVar7, puVar9, uVar5); /* compiler REP MOVS byte copy */
        }
        local_14 = local_14 + iVar4;
        local_18 = local_18 + 1;
        iVar3 = iVar3 + 0x52;
      } while (local_18 < STField<int>(this,0x226));
    }
    if (local_10 != 0) {
      *(int *)(local_8 + 0x3d + (int)local_c) = local_10;
      puVar7 = (byte *)(local_8 + 0x41 + (int)local_c);
      puVar9 = reinterpret_cast<byte *>((STField<undefined4 *>(this,0x23b)));
      puVar10 = reinterpret_cast<uint *>(puVar7);
      for (iVar3 = (STField<int>(this,0x237) * 3 & 0x1fffffffU) << 1; iVar3 != 0;
          iVar3 = iVar3 + -1) {
        *puVar10 = *puVar9;
        puVar9 = reinterpret_cast<byte *>((puVar9 + 1));
        puVar10 = puVar10 + 1;
      }
      for (iVar3 = 0; iVar3 != 0; iVar3 = iVar3 + -1) {
        *(undefined1 *)puVar10 = *(undefined1 *)puVar9;
        puVar9 = (byte *)((int)puVar9 + 1);
        puVar10 = (undefined4 *)((int)puVar10 + 1);
      }
      iVar3 = STField<int>(this,0x237);
      puVar9 = reinterpret_cast<byte *>((STField<undefined4 *>(this,0x23f)));
      puVar7 = reinterpret_cast<byte *>((puVar7 + iVar3 * 6));
      for (; iVar3 != 0; iVar3 = iVar3 + -1) {
        *puVar7 = *puVar9;
        puVar9 = reinterpret_cast<byte *>((puVar9 + 1));
        puVar7 = reinterpret_cast<byte *>((puVar7 + 1));
      }
    }
  }
  *param_1 = local_8 + 0x3d + local_10;
  return local_c;
}

// 00601D10 FUN_00601d10
#line 4 "decomp/ST.exe/functions/00601D10/decomp.c"
/* [STPrototypeApplier] Propagated parameter 0.
   Evidence: 00601500 -> 00601D10 @ 00601B22;
   SubmarineTitans::Recovered::HiddenThis::AnonReceiver_00601500::FUN_00601500 parameter param_7 |
   00615FD0 -> 00601D10 @ 0061608F; MOVSX at 0061607F establishes signed source width 2 | 00615FD0
   -> 00601D10 @ 006160D0; MOVSX at 006160C0 establishes signed source width 2

   [STReturnSemanticsApplier] ignored_eax_void.
   Evidence: all observed direct callers ignore the return register (ignored=10, used=0), and
   decompilation contains no value return

   [STPrototypeApplier] Propagated parameter 4.
   Evidence: 005F5700 -> 00601D10 @ 005F5980; unproven partial register write at 005F594A | 00601500
   -> 00601D10 @ 00601B22;
   SubmarineTitans::Recovered::HiddenThis::AnonReceiver_00601500::FUN_00601500 parameter param_10 |
   00615FD0 -> 00601D10 @ 0061608F; unproven partial register write at 0061605A | 00615FD0 ->
   00601D10 @ 006160D0; unproven partial register write at 0061609B | 00625730 -> 00601D10 @
   00625A8B; literal 65535 at 00625A76 | 00625730 -> 00601D10 @ 00625DCD; literal 65535 at 00625DB8
   | 0063E700 -> 00601D10 @ 0063E819; unproven partial register write at 0063E7FB | 0063E700 ->
   00601D10 @ 0063E8B6; unproven partial register write at 0063E898 | 0063E9C0 -> 00601D10 @
   0063ED56; unproven partial register write at 0063ED2B | 0063E9C0 -> 00601D10 @ 0063EDDD; unproven
   partial register write at 0063EDB2 | 0063E9C0 -> 00601D10 @ 0063EF70; unproven partial register
   write at 0063EF45

   [STPrototypeApplier] Propagated parameter 1.
   Evidence: 00601500 -> 00601D10 @ 00601B22;
   SubmarineTitans::Recovered::HiddenThis::AnonReceiver_00601500::FUN_00601500 parameter param_8

   [STPrototypeApplier] Propagated parameter 3.
   Evidence: 00601500 -> 00601D10 @ 00601B22;
   SubmarineTitans::Recovered::HiddenThis::AnonReceiver_00601500::FUN_00601500 parameter param_9

   [STPrototypeApplier] Propagated parameter 5.
   Evidence: 00601500 -> 00601D10 @ 00601B22;
   SubmarineTitans::Recovered::HiddenThis::AnonReceiver_00601500::FUN_00601500 parameter param_11 */

void __stdcall st::fn_00601D10(int param_1,int param_2,RecoveredRecord_00601D10_11B39116 *param_3,short param_4,
                 ushort param_5,int param_6,undefined4 param_7)

{
  int iVar1;
  uint local_40 [5];
  int *local_2c;
  int local_20 [3];
  ushort local_14;
  short local_12;

  if (param_3 != nullptr) {
    memset(local_20, 0, 0x1c); /* compiler bulk-zero initialization */
    iVar1 = 0;
    memset(local_40, 0, 0x20); /* compiler bulk-zero initialization */
    local_20[2] = param_1;
    local_20[0] = param_2;
    local_14 = param_5;
    local_12 = param_4;
    local_40[2] = param_3->field_0008;
    local_20[1] = param_6;
    local_2c = local_20;
    local_40[3] = 2;
    local_40[4] = param_7;
    /* ST_CALLSITE[00601D7B]: CALL dword ptr [EDX + 0x18] */
    (*g_playSystem_00802A38->vtable->SendMessage)
              (reinterpret_cast<SystemWithNamedObjClassTy *>(g_playSystem_00802A38),(int)local_40);
  }
  return;
}

// 00601DB0 FUN_00601db0
#line 1 "decomp/ST.exe/functions/00601DB0/decomp.c"

/* [STSwitchEnumApplier] Switch target param_1 uses
   /SubmarineTitans/Recovered/Enums/Global_sub_00601DB0_param_1Enum. Cases:
   CASE_0=0;CASE_A6=166;CASE_A7=167;CASE_AF=175;CASE_BD=189;CASE_DC=220;CASE_DD=221;CASE_DE=222;CASE_DF=223;CASE_E0=224;CASE_FD=253;CASE_FE=254
   [STAbiConsistencyApplier] full_eax_return target=return:-1: return=/int Evidence: all observed
   callers consume full EAX (2), none consume AL/AX, and every RET path defines full EAX; generic
   void/unsized transport requires at least two callers; sites=005FF430 @ 005FF47B -> read as EAX on
   every CFG path | 0061C5F0 @ 0061C629 -> read as EAX on every CFG path */

int __stdcall st::fn_00601DB0(Global_sub_00601DB0_param_1Enum param_1)

{
  switch(param_1) {
  case CASE_0:
    return 0;
  default:
    return 1;
  case CASE_A6:
  case CASE_A7:
  case CASE_AF:
  case CASE_BD:
    return 3;
  case CASE_DC:
  case CASE_DD:
  case CASE_DE:
  case CASE_DF:
  case CASE_E0:
    return 4;
  case CASE_FD:
    return 2;
  case CASE_FE:
    return 5;
  }
}

// 006023C0 CreateSTDest
#line 4 "decomp/ST.exe/functions/006023C0/decomp.c"
/* [STUnclaimedCodeApplier] Exact function entry recovered from thunk_target.
   Evidence: P:007CAA14>00404124

   [STObjectFactoryApplier] Central object factory for 0x015A (ST_OBJECT_ST_DEST).
   Evidence: registry[94] at 007CAA10 stores type 0x015A and executable pointer 00404124; allocation
   size 943 uniquely matches /STDestC */

STDestC * __cdecl st::fn_006023C0(void)

{
  STDestC *pSVar1;

  /* ST_CALLSITE[006023C5]: CALL 0x006b04d0; direct=006B04D0 FUN_006b04d0; [STCallResultViewApplier] readability_validated; exact direct-call result=pointer:/STDestC; signature=__stdcall;pointer:/STDestC;/uint */
  pSVar1 = st::pointer_boundary_cast<STDestC *>(st::fn_006B04D0(0x3af));
  if (pSVar1 != nullptr) {
    pSVar1 = st::fn_0040445D(pSVar1);
    return pSVar1;
  }
  return nullptr;
}

// 006027F0 FUN_006027f0
#line 4 "decomp/ST.exe/functions/006027F0/decomp.c"
void __thiscall st::fn_006027F0(void *this,char *param_1)

{
  char cVar1;
  uint uVar2;
  char *pcVar4;
  char *pcVar5;
  char *pcVar4_mg1;
  char *pcVar4_mg0;

  uVar2 = 0xffffffff;
  pcVar4_mg0 = param_1;
  do {
    if (uVar2 == 0) break;
    uVar2 = uVar2 - 1;
    cVar1 = *pcVar4_mg0;
    pcVar4_mg0 = pcVar4_mg0 + 1;
  } while (cVar1 != '\0');
  if (0x103 < ~uVar2 - 1) {
    st::fn_0072E340((char *)((int)this + 0x26a),param_1,0x103);
    STField<undefined1>(this,0x36d) = 0;
    return;
  }
  uVar2 = 0xffffffff;
  do {
    pcVar4_mg1 = param_1;
    if (uVar2 == 0) break;
    uVar2 = uVar2 - 1;
    pcVar4_mg1 = param_1 + 1;
    cVar1 = *param_1;
    param_1 = pcVar4_mg1;
  } while (cVar1 != '\0');
  uVar2 = ~uVar2;
  pcVar4 = pcVar4_mg1 + -uVar2;
  pcVar5 = (char *)((int)this + 0x26a);
  memmove(pcVar5, pcVar4, uVar2); /* compiler REP MOVS byte copy */
  return;
}

// 00602880 FUN_00602880
#line 4 "decomp/ST.exe/functions/00602880/decomp.c"
undefined4 st::fn_00602880(void)

{
  return 0xff;
}

// 006028A0 FUN_006028a0
#line 4 "decomp/ST.exe/functions/006028A0/decomp.c"
int __thiscall st::fn_006028A0(void *this,int param_1,int param_2,int param_3)

{
  VisibleClassTy *pVVar1;
  int iVar2;
  int iVar3;
  void *local_8;

  iVar3 = param_2;
  iVar2 = STField<int>(this,0x211);
  if ((((STField<int>(iVar2,0x48) <= param_1) && (param_1 <= STField<int>(iVar2,0x58))) &&
      (STField<int>(iVar2,0x44) <= param_2)) && (param_2 <= STField<int>(iVar2,0x54))) {
    local_8 = this;
    iVar2 = st::fn_006DDBD0();
    pVVar1 = g_visibleClass_00802A88;
    if (iVar2 == 0) {
      return 0;
    }
    if (g_visibleClass_00802A88 == nullptr) {
      return iVar2;
    }
    if (DAT_0080874d == -1) {
      return iVar2;
    }
    if (g_visibleClass_00802A88->field_00F8 == 0) {
      return iVar2;
    }
    /* ST_CALLSITE[0060291F]: CALL 0x00403f53; direct=00403F53 VisibleClassTy::sub_00558C00 */
    st::fn_00403F53
              (g_visibleClass_00802A88,g_visibleClass_00802A88->field_010C,param_1,iVar3,&param_2,
               reinterpret_cast<int *>(&local_8));
    if (param_3 < 0) {
      return iVar2;
    }
    if (4 < param_3) {
      return iVar2;
    }
    if (param_2 < 0) {
      return iVar2;
    }
    if (pVVar1->field_0030 <= param_2) {
      return iVar2;
    }
    iVar3 = g_centeredOffsets5[param_3] + (int)local_8;
    if (iVar3 < 0) {
      return iVar2;
    }
    if (pVVar1->field_0034 <= iVar3) {
      return iVar2;
    }
    if (pVVar1->field_004C == nullptr) {
      return iVar2;
    }
    if (pVVar1->field_004C[param_2 + iVar3 * pVVar1->field_0030] != 0) {
      return iVar2;
    }
  }
  return 0;
}

// 006029C0 FUN_006029c0
#line 1 "decomp/ST.exe/functions/006029C0/decomp.c"

/* [STAbiConsistencyApplier] full_eax_return target=return:-1: return=/int Evidence: all observed
   callers consume full EAX (2), none consume AL/AX, and every RET path defines full EAX; generic
   void/unsized transport requires at least two callers; sites=00601F80 @ 00602072 -> read as EAX on
   every CFG path | 00602BE0 @ 00602BF5 -> read as EAX on every CFG path */

int __stdcall st::fn_006029C0(void)

{
  byte *this;
  short sVar1;
  int local_EAX_41;
  char *text;
  int iVar3;
  int iVar2;
  InternalExceptionFrame local_50;
  AnonShape_006029C0_E1371936 *local_c;
  int local_8;

  local_8 = 0;
  local_50.previous = g_currentExceptionFrame;
  g_currentExceptionFrame = &local_50;

  local_EAX_41 = st::fn_0072D7F0(local_50.jumpBuffer,0);
  if (local_EAX_41 == 0) {
    if (local_c->field_0241 == 1) {
      text = (&PTR_s_Dest4_0_007cec00)[local_c->field_0372];
    }
    else {
      text = (&PTR_s_Dest1_0_007cebec)[local_c->field_0372];
    }
    this = &local_c->field_0x1d5;
    /* ST_CALLSITE[00602A35]: CALL 0x00404183; direct=00404183 STT3DSprC::LoadSequence */
    iVar3 = st::fn_00404183(reinterpret_cast<STT3DSprC *>(this),0xe,PTR_00806774,text,CASE_1D);
    if (iVar3 == 0) {

      st::fn_00405AA6(this,'\x0e');
      /* ST_CALLSITE[00602A56]: CALL 0x00401064; direct=00401064 STT3DSprC::SetCurFase */
      st::fn_00401064(reinterpret_cast<STT3DSprC *>(this),'\x0e',local_c->field_0387);
      /* ST_CALLSITE[00602A6C]: CALL 0x00405240; direct=00405240 STT3DSprC::StartShow */
      st::fn_00405240(reinterpret_cast<STT3DSprC *>(this),0xe,g_playSystem_00802A38->field_00E4);
      /* ST_CALLSITE[00602A79]: CALL 0x00405ca9; direct=00405CA9 STT3DSprC::sub_004ACEF0 */
      st::fn_00405CA9(reinterpret_cast<STT3DSprC *>(this),PTR_008073cc);
      local_c->field_037A = 1;
      if (-1 < local_c->field_0249) {
        /* ST_CALLSITE[00602AB1]: CALL 0x00404183; direct=00404183 STT3DSprC::LoadSequence */
        iVar3 = st::fn_00404183
                          (reinterpret_cast<STT3DSprC *>(this),0xc,PTR_00806774,
                           (&PTR_s_dest0s0_007cec3c)[local_c->field_0249 + local_c->field_0372 * 8],
                           CASE_1D);
        if (iVar3 != 0) {
          return local_8;
        }
        /* ST_CALLSITE[00602AC9]: CALL 0x00401064; direct=00401064 STT3DSprC::SetCurFase */
        st::fn_00401064(reinterpret_cast<STT3DSprC *>(this),'\f',local_c->field_038F);

        st::fn_00405AA6(this,'\f');
        /* ST_CALLSITE[00602ADB]: CALL 0x004030bc; direct=004030BC STT3DSprC::ShowCurFase */
        st::fn_004030BC(reinterpret_cast<STT3DSprC *>(this),'\f');
        /* ST_CALLSITE[00602AF0]: CALL 0x00405240; direct=00405240 STT3DSprC::StartShow */
        st::fn_00405240(reinterpret_cast<STT3DSprC *>(this),0xc,g_playSystem_00802A38->field_00E4);
        st::fn_006E9EF0(static_cast<ST3DSMAPContext *>(local_c->field_0211),local_c->field_01ED,0xc,1,0,0,30000);
      }
      local_c->field_036E = 2;
      sVar1 = PTR_00806724->entryCount;
      local_c->field_039F = 0xff;
      local_c->field_0397 = sVar1 + -1;

      iVar2 = st::fn_004052CC(reinterpret_cast<STT3DSprC *>(this));
      local_c->field_039B = iVar2;
      g_currentExceptionFrame = local_50.previous;
      return 1;
    }
  }
  else {
    g_currentExceptionFrame = local_50.previous;
  }
  return local_8;
}

// 00603090 FUN_00603090
#line 4 "decomp/ST.exe/functions/00603090/decomp.c"
void __thiscall st::fn_00603090(void *this,int param_1)

{
  short sVar1;

  if ((STField<int>(this,0x36e) == 0) && (param_1 != 0)) {
    sVar1 = PTR_00806724->entryCount;
    STField<undefined1>(this,0x39f) = 0xff;
    STField<int>(this,0x397) = sVar1 + -1;
    STField<undefined4>(this,0x36e) = 2;
  }
  if ((STField<int>(this,0x36e) == 1) && (param_1 == 0)) {
    STField<undefined4>(this,0x397) = 0;
    STField<undefined1>(this,0x39f) = 1;
    STField<undefined4>(this,0x36e) = 2;
  }
  return;
}

// 006034E0 FUN_006034e0
#line 4 "decomp/ST.exe/functions/006034E0/decomp.c"
/* [STPrototypeApplier] Propagated parameter 0.
   Evidence: 0064DDA0 -> 006034E0 @ 0064DE5A; AiEventClassTy::_CreateDest parameter param_3; MOVSX
   at 0064DE10 establishes signed source width 2

   [STPrototypeApplier] Propagated parameter 1.
   Evidence: raw retained-width parameter lifetime: width=2, reads=1, sites=0060353F MOV DX,word ptr
   [EBP + 0xc]

   [STPrototypeApplier] Propagated parameter 2.
   Evidence: raw retained-width parameter lifetime: width=2, reads=1, sites=00603549 MOV AX,word ptr
   [EBP + 0x10]

   [STPrototypeApplier] Propagated parameter 4.
   Evidence: 0064DDA0 -> 006034E0 @ 0064DE5A; AiEventClassTy::_CreateDest parameter param_2; MOVSX
   at 0064DE51 establishes signed source width 2 */

void __cdecl
st::fn_006034E0(short param_1,ushort param_2,ushort param_3,int param_4,int param_5,char *param_6,
            char *param_7,undefined4 param_8)

{
  char cVar1;
  uint uVar3;
  uint uVar4;
  char *pcVar5;
  char *pcVar7;
  uint local_144 [5];
  int local_130;
  int local_12c;
  uint local_128;
  uint local_124;
  short local_120;
  ushort local_11e;
  ushort local_11c;
  char local_11a [14];
  byte local_10c;
  char local_10b [259];
  byte local_8;
  char *pcVar5_mg1;
  char *pcVar5_mg0;
  char *pcVar5_mg4;
  char *pcVar5_mg3;

  memset(local_144, 0, 0x13d); /* compiler bulk-zero initialization */
  local_144[3] = 1;
  local_144[0] = 0x1b8;
  local_144[1] = 0;
  local_144[2] = 0;
  local_130 = param_4;
  local_144[4] = (uint)(param_4 == 0);
  local_12c = param_5;
  local_120 = param_1;
  local_11e = param_2;
  local_11c = param_3;
  local_124 = param_8;
  uVar3 = 0xffffffff;
  pcVar5_mg0 = param_6;
  do {
    if (uVar3 == 0) break;
    uVar3 = uVar3 - 1;
    cVar1 = *pcVar5_mg0;
    pcVar5_mg0 = pcVar5_mg0 + 1;
  } while (cVar1 != '\0');
  local_128 = 0;
  if (~uVar3 - 1 < 0xf) {
    uVar3 = 0xffffffff;
    do {
      pcVar5_mg1 = param_6;
      if (uVar3 == 0) break;
      uVar3 = uVar3 - 1;
      pcVar5_mg1 = param_6 + 1;
      cVar1 = *param_6;
      param_6 = pcVar5_mg1;
    } while (cVar1 != '\0');
    uVar3 = ~uVar3;
    pcVar5 = pcVar5_mg1 + -uVar3;
    pcVar7 = local_11a;
    memmove(pcVar7, pcVar5, uVar3); /* compiler REP MOVS byte copy */
    uVar4 = 0;
  }
  else {
    st::fn_0072E340(local_11a,param_6,0xe);
    local_10c = 0;
  }
  uVar3 = 0xffffffff;
  pcVar5_mg3 = param_7;
  do {
    if (uVar3 == 0) break;
    uVar3 = uVar3 - 1;
    cVar1 = *pcVar5_mg3;
    pcVar5_mg3 = pcVar5_mg3 + 1;
  } while (cVar1 != '\0');
  if (~uVar3 - 1 < 0x104) {
    uVar3 = 0xffffffff;
    do {
      pcVar5_mg4 = param_7;
      if (uVar3 == 0) break;
      uVar3 = uVar3 - 1;
      pcVar5_mg4 = param_7 + 1;
      cVar1 = *param_7;
      param_7 = pcVar5_mg4;
    } while (cVar1 != '\0');
    uVar3 = ~uVar3;
    pcVar5 = pcVar5_mg4 + -uVar3;
    pcVar7 = local_10b;
    memmove(pcVar7, pcVar5, uVar3); /* compiler REP MOVS byte copy */
  }
  else {
    st::fn_0072E340(local_10b,param_7,0x103);
    local_8 = 0;
  }
  /* ST_CALLSITE[00603631]: CALL dword ptr [EDX + 0x8] */
  g_playSystem_00802A38->vfunc_8(0x15a,nullptr,nullptr,(short)local_144,0);
  return;
}

// 006036A0 FUN_006036a0
#line 4 "decomp/ST.exe/functions/006036A0/decomp.c"
undefined4 __cdecl st::fn_006036A0(short param_1,short param_2,short param_3,int param_4)

{
  int iVar1;

  iVar1 = st::fn_00404D3B(param_1,param_2,param_3);
  if (iVar1 != 0) {
    if (param_4 == 0) {
      return 1;
    }
    iVar1 = st::fn_00404D3B(param_1,param_2 + 1,param_3);
    if (iVar1 != 0) {
      iVar1 = st::fn_00404D3B(param_1 + 1,param_2,param_3);
      if ((iVar1 != 0) && (iVar1 = st::fn_00404D3B(param_1 + 1,param_2 + 1,param_3), iVar1 != 0))
      {
        return 1;
      }
    }
  }
  return 0;
}

// 00604050 CreateSTExplosion
#line 4 "decomp/ST.exe/functions/00604050/decomp.c"
/* [STUnclaimedCodeApplier] Exact function entry recovered from thunk_target.
   Evidence: P:007CA7CC>00405079

   [STObjectFactoryApplier] Central object factory for 0x0124 (ST_OBJECT_ST_EXPLOSION).
   Evidence: registry[21] at 007CA7C8 stores type 0x0124 and executable pointer 00405079; allocation
   size 703 uniquely matches /STExplosion */

STExplosion * __cdecl st::fn_00604050(void)

{
  STExplosion *pSVar1;

  /* ST_CALLSITE[00604055]: CALL 0x006b04d0; direct=006B04D0 FUN_006b04d0; [STCallResultViewApplier] readability_validated; exact direct-call result=pointer:/STExplosion; signature=__stdcall;pointer:/STExplosion;/uint */
  pSVar1 = st::pointer_boundary_cast<STExplosion *>(st::fn_006B04D0(0x2bf));
  if (pSVar1 != nullptr) {
    pSVar1 = st::fn_004053CB(pSVar1);
    return pSVar1;
  }
  return nullptr;
}

// 00604160 FUN_00604160
#line 4 "decomp/ST.exe/functions/00604160/decomp.c"
/* [STPrototypeApplier] Propagated return.
   Evidence: 00604160 returns return of sub_006E60A0 @ 00604186 */

int __fastcall st::fn_00604160(RecoveredRecord_00604160_F1552931 *param_1)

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

// 006042D0 FUN_006042d0
#line 4 "decomp/ST.exe/functions/006042D0/decomp.c"
/* [STReturnSemanticsApplier] machine_eax_return.
   Evidence: every reachable RET has a full-width EAX definition established inside the callee; at
   least two direct callers consume it and no caller-use path is unresolved; machine CFG audit:
   used=3, ignored=0, unknown=0 */

int __thiscall st::fn_006042D0(void *this,STMessageId param_1)

{
  int iVar1;
  int iVar2;
  STMessage *pSVar3;
  uint *puVar4;
  STMessage local_24;

  iVar2 = 0;
  pSVar3 = &local_24;
  for (iVar1 = 8; iVar1 != 0; iVar1 = iVar1 + -1) {
    pSVar3->unknown_00 = 0;
    pSVar3 = reinterpret_cast<STMessage *>(&pSVar3->unknown_04);
  }
  local_24.id = param_1;
  iVar1 = 0;
  if (0 < STField<int>(this,0x269)) {
    puVar4 = (undefined4 *)((int)this + 0x219);
    do {
      if ((STParticleC *)*puVar4 != nullptr) {
        iVar1 = iVar1 + 1;
        /* ST_CALLSITE[0060430F]: CALL 0x00405c9a; direct=00405C9A STParticleC::GetMessage */
        st::fn_00405C9A((STParticleC *)*puVar4,&local_24);
      }
      iVar2 = iVar2 + 1;
      puVar4 = puVar4 + 1;
    } while (iVar2 < STField<int>(this,0x269));
  }
  return iVar1;
}

// 00604820 FUN_00604820
#line 4 "decomp/ST.exe/functions/00604820/decomp.c"
/* [STAbiConsistencyApplier] machine_parameter_pointer_role target=parameter:0: parameter=/void *32
   Evidence: generic machine-word parameter reaches only unscaled address bases: direct_reads=1,
   pointer_dereferences=3, scalar_uses=0; sites=00604826 dereference: MOV EAX,dword ptr [EBX +
   0x269] | 00604837 dereference: MOV ECX,dword ptr [ESI] | 00604844 dereference: MOV EAX,dword ptr
   [EBX + 0x269] */

void __fastcall st::fn_00604820(RecoveredRecord_00604820_51E8C765 *param_1)

{
  uint *puVar1;
  int iVar2;

  iVar2 = 0;
  if (0 < param_1->field_0269) {
    puVar1 = reinterpret_cast<uint *>(&param_1->field_0x219);
    do {
      if ((STParticleC *)*puVar1 != nullptr) {
        /* ST_CALLSITE[0060483F]: CALL 0x004058d0; direct=004058D0 STParticleC::sub_00629E60 */
        st::fn_004058D0((STParticleC *)*puVar1,1);
      }
      iVar2 = iVar2 + 1;
      puVar1 = puVar1 + 1;
    } while (iVar2 < param_1->field_0269);
  }
  return;
}

// 00604870 FUN_00604870
#line 4 "decomp/ST.exe/functions/00604870/decomp.c"
uint __thiscall st::fn_00604870(void *this,undefined4 *param_1)

{
  DArrayTy *pDVar1;
  uint uVar2;

  if (STField<int>(this,0x215) == 0) {
    pDVar1 = st::fn_006AE290(nullptr,10,0x20,0x14);
    STField<DArrayTy *>(this,0x215) = pDVar1;
  }
  if (STField<DArrayTy *>(this,0x215) != nullptr) {
    uVar2 = st::fn_006AE1C0(STField<DArrayTy *>(this,0x215),param_1);
    return uVar2;
  }
  return 0xffffffff;
}

// 006048E0 FUN_006048e0
#line 4 "decomp/ST.exe/functions/006048E0/decomp.c"
int __fastcall st::fn_006048E0(AnonShape_006048E0_C1705B76 *param_1)

{
  uint index;
  DArrayTy *pDVar1;
  void *pvVar2;
  int iVar3;
  int iVar4;

  iVar4 = 0;
  if ((param_1->field_0215 != nullptr) &&
     (index = param_1->field_0215->count, 0 < (int)index)) {
    while (index = index - 1, -1 < (int)index) {
      pDVar1 = param_1->field_0215;
      if (index < pDVar1->count) {
        pvVar2 = DArrayAt<void>(pDVar1, index);
      }
      else {
        pvVar2 = nullptr;
      }
      if ((STField<int>(pvVar2,0x10) == 10) &&

         (iVar3 = st::fn_00404C37(param_1,STField<int>(pvVar2,0x14)), iVar3 != 0)) {
        iVar4 = iVar4 + 1;
      }

      st::fn_006B0C70(param_1->field_0215,index);
    }
  }
  return iVar4;
}

// 00604A00 FUN_00604a00
#line 4 "decomp/ST.exe/functions/00604A00/decomp.c"
/* [STAbiConsistencyApplier] full_eax_return target=return:-1: return=/int Evidence: all observed
   callers consume full EAX (2), none consume AL/AX, and every RET path defines full EAX; generic
   void/unsized transport requires at least two callers; sites=006048E0 @ 00604925 -> read as EAX on
   every CFG path | 00604970 @ 006049B5 -> read as EAX on every CFG path */

int __thiscall st::fn_00604A00(void *this,int param_1)

{
  STParticleC *this_00;
  int iVar1;
  STMessage *pSVar2;
  STMessage local_24;

  iVar1 = 0;
  /* ST_PSEUDO[raw_pointer_offset]: candidate structure field after proof; otherwise retain buffer arithmetic */
  if (((-1 < param_1) && (param_1 <= STField<int>(this,0x269))) &&
     (this_00 = *(STParticleC **)((int)this + param_1 * 4 + 0x219), this_00 != nullptr))
  {
    pSVar2 = &local_24;
    for (iVar1 = 8; iVar1 != 0; iVar1 = iVar1 + -1) {
      pSVar2->unknown_00 = 0;
      pSVar2 = reinterpret_cast<STMessage *>(&pSVar2->unknown_04);
    }
    local_24.id = MESS_SHARED_0003;
    /* ST_CALLSITE[00604A3E]: CALL 0x00405c9a; direct=00405C9A STParticleC::GetMessage */
    st::fn_00405C9A(this_00,&local_24);
    st::fn_0072E2B0(reinterpret_cast<HoloTy *>(this_00));
    iVar1 = 1;
    *(undefined4 *)((int)this + param_1 * 4 + 0x219) = 0;
  }
  return iVar1;
}

// 00604EE0 FUN_00604ee0
#line 4 "decomp/ST.exe/functions/00604EE0/decomp.c"
int __thiscall st::fn_00604EE0(void *this,int *param_1)

{
  uint *puVar1;
  int iVar2;
  int *piVar3;
  STMessage *pSVar4;
  int *piVar5;
  STMessage local_2c;
  void *local_c;
  int local_8;

  piVar5 = param_1;
  pSVar4 = &local_2c;
  for (iVar2 = 8; iVar2 != 0; iVar2 = iVar2 + -1) {
    pSVar4->unknown_00 = 0;
    pSVar4 = reinterpret_cast<STMessage *>(&pSVar4->unknown_04);
  }
  iVar2 = 0;
  local_8 = 0;
  local_2c.id = MESS_ID_CREATE;
  int * param_1_after_write = nullptr; /* compiler stack-slot lifetime split */
  if (0 < STField<int>(this,0x269)) {
    piVar3 = (int *)((int)this + 0x219);
    local_c = this;
    do {
      if (*piVar3 != 0) {
        puVar1 = st::fn_0040257C();
        *piVar3 = (int)puVar1;
        STField<void *>(puVar1,0xce) = this;
        *(int **)(*piVar3 + 0xd2) = param_1_after_write;
        iVar2 = *piVar5;
        local_8 = local_8 + 4 + iVar2;
        local_2c.arg0.ptr = piVar5 + 1;
        /* ST_CALLSITE[00604F52]: CALL 0x00405c9a; direct=00405C9A STParticleC::GetMessage */
        st::fn_00405C9A((STParticleC *)*piVar3,&local_2c);
        piVar5 = (int *)((int)(piVar5 + 1) + iVar2);
        iVar2 = local_8;
        this = local_c;
      }
      param_1_after_write = (int *)((int)param_1_after_write + 1);
      piVar3 = piVar3 + 1;
    } while ((int)param_1_after_write < STField<int>(this,0x269));
    return iVar2;
  }
  return 0;
}

// 00604FC0 FUN_00604fc0
#line 4 "decomp/ST.exe/functions/00604FC0/decomp.c"
undefined4 __thiscall st::fn_00604FC0(void *this,RecoveredRecordView_00604A90_D1F27465 *param_1)

{
  DArrayTy *pDVar1;
  int *piVar2;
  int iVar3;
  RecoveredRecordView_00604A90_D1F27465 *pRVar5;
  byte *puVar6;
  uint uVar7;
  byte *puVar8;
  int *piVar9;
  int *piVar10;

  pRVar5 = param_1;
  puVar6 = (byte *)((int)this + 0x1d5);
  memmove(puVar6, pRVar5, 0x40); /* compiler REP MOVS byte copy */
  iVar3 = 0;
  STField<undefined4>(this,0x215) = *(undefined4 *)&param_1->field_0x40;
  puVar6 = reinterpret_cast<byte *>(&param_1->field_0x44);
  puVar8 = (byte *)((int)this + 0x219);
  memmove(puVar8, puVar6, 0x50); /* compiler REP MOVS byte copy */
  piVar9 = reinterpret_cast<int *>(&param_1->field_0xe2);
  STField<undefined4>(this,0x269) = *(undefined4 *)&param_1->field_0x94;
  STField<undefined1>(this,0x26d) = param_1->field_0x98;
  STField<undefined4>(this,0x26e) = param_1->field_0099;
  STField<undefined4>(this,0x2b7) = param_1->field_00DE;
  STField<undefined4>(this,699) = 0;
  STField<undefined4>(this,0x272) = param_1->field_009D;
  STField<undefined4>(this,0x276) = param_1->field_00A1;
  STField<undefined4>(this,0x27a) = param_1->field_00A5;
  STField<undefined4>(this,0x27e) = param_1->field_00A9;
  if (STField<int>(this,0x215) != 0) {
    iVar3 = *piVar9;
    pDVar1 = st::fn_006B0060(nullptr,reinterpret_cast<uint *>(&param_1[1].field_0x2));
    STField<DArrayTy *>(this,0x215) = pDVar1;
    piVar9 = reinterpret_cast<int *>((&param_1[1].field_0x2 + iVar3));
  }
  iVar3 = STField<int>(this,0x269);
  if (iVar3 != 0) {
    uVar7 = 0;
    if (0 < iVar3) {
      piVar2 = (int *)((int)this + 0x219);
      piVar10 = piVar9;
      do {
        if (*piVar2 != 0) {
          uVar7 = uVar7 + 4 + *piVar10;
          piVar10 = (int *)((int)piVar10 + *piVar10 + 4);
        }
        piVar2 = piVar2 + 1;
        iVar3 = iVar3 + -1;
      } while (iVar3 != 0);
      if (uVar7 != 0) {
        /* ST_CALLSITE[006050A9]: CALL 0x006aac70; direct=006AAC70 Library::DKW::LIB::MemAlloc; [STCallResultViewApplier] presentation_only; exact direct-call result=pointer:/int; source view only; no Ghidra override */
        piVar2 = static_cast<int *>(st::fn_006AAC70(uVar7));
        STField<int *>(this,0x2b3) = piVar2;
        memmove(piVar2, piVar9, uVar7); /* compiler REP MOVS byte copy */
      }
    }
  }
  return 0;
}

// 006057C0 FUN_006057c0
#line 4 "decomp/ST.exe/functions/006057C0/decomp.c"
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void __fastcall st::fn_006057C0(STExplosionC *param_1)

{
  uint *puVar1;
  uint uVar2;
  short sVar3;
  VisibleClassTy *pVVar4;
  int iVar5;
  int iVar6;
  int local_10;
  int local_c;
  int local_8;

  pVVar4 = g_visibleClass_00802A88;
  if (param_1->field_02AF != nullptr) {
    if (g_visibleClass_00802A88 != nullptr) {
      iVar6 = param_1->field_0292;
      local_8 = STBiasedDiv16(iVar6, 200); /* exact signed 16-bit grid-index division */
      iVar6 = param_1->field_028E;
      iVar6 = STBiasedDiv16(iVar6, 0xc9); /* exact signed 16-bit grid-index division */
      iVar5 = param_1->field_028A;
      iVar5 = STBiasedDiv16(iVar5, 0xc9); /* exact signed 16-bit grid-index division */
      if ((((((DAT_0080874d == -1) || (g_visibleClass_00802A88->field_00F8 == 0)) ||
            /* ST_CALLSITE[0060589F]: CALL 0x00403f53; direct=00403F53 VisibleClassTy::sub_00558C00 */
            (st::fn_00403F53
                       (g_visibleClass_00802A88,g_visibleClass_00802A88->field_010C,iVar5,iVar6,
                        &local_c,&local_10), local_8 < 0)) || ((4 < local_8 || (local_c < 0)))) ||
          ((pVVar4->field_0030 <= local_c ||
           ((local_10 = g_centeredOffsets5[local_8] + local_10, local_10 < 0 ||
            (pVVar4->field_0034 <= local_10)))))) ||
         ((pVVar4->field_004C == nullptr ||
          (pVVar4->field_004C[local_c + local_10 * pVVar4->field_0030] != 0)))) {
        if (param_1->field_0286 == 0) {
          st::fn_00402982(param_1->field_02AF,0);
          param_1->field_0286 = 1;
        }
      }
      else if (param_1->field_0286 != 0) {
        /* ST_CALLSITE[0060591D]: CALL 0x00403d0f; direct=00403D0F STT3DSprC::sub_004AD430 */
        st::fn_00403D0F(param_1->field_02AF);
        param_1->field_0286 = 0;
      }
    }
    if (param_1->field_0286 == 1) {
      uVar2 = param_1->field_0296;
      puVar1 = &param_1->field_0282;
      if ((int)uVar2 < st::storage_bit_cast<int>(static_cast<uint32_t>((&DAT_007cee44)[param_1->field_0282]))) {
        /* ST_CALLSITE[0060595F]: CALL 0x00401064; direct=00401064 STT3DSprC::SetCurFase */
        st::fn_00401064(param_1->field_02AF,'\r',uVar2);
        /* ST_CALLSITE[0060596C]: CALL 0x004030bc; direct=004030BC STT3DSprC::ShowCurFase */
        st::fn_004030BC(param_1->field_02AF,'\r');
        /* ST_CALLSITE[006059BF]: CALL 0x004045d9; direct=004045D9 STT3DSprC::sub_004AD3C0 */
        st::fn_004045D9
                  (param_1->field_02AF,(float)param_1->field_028A * _DAT_007904f8 * _DAT_007904f0,
                   (float)param_1->field_028E * _DAT_007904f8 * _DAT_007904f0,
                   (float)param_1->field_0292 * _DAT_007904f8 * _DAT_007904f0 + _DAT_007904fc);
      }
      else if (uVar2 == (&DAT_007cee44)[param_1->field_0282]) {
        /* ST_CALLSITE[006059D0]: CALL 0x00404264; direct=00404264 STT3DSprC::StopShow */
        st::fn_00404264(param_1->field_02AF,0xd);
      }
      iVar6 = param_1->field_0296 + 1;
      param_1->field_0296 = iVar6;
      if (*(int *)(&DAT_007cedf4 + *puVar1 * 4) <= iVar6) {
        if ((iVar6 == *(int *)(&DAT_007cedf4 + *puVar1 * 4)) &&
           /* ST_CALLSITE[006059FE]: CALL 0x00405bdc; direct=00405BDC STExplosionC::LoadImagSpr */
           (iVar6 = st::fn_00405BDC(param_1,st::machine_word_boundary_cast<undefined4>(puVar1),0,'\x01'), iVar6 == 0)) {
          param_1->field_029E = 1;
        }
        if (param_1->field_029E != '\0') {
          /* ST_CALLSITE[00605A27]: CALL 0x00401064; direct=00401064 STT3DSprC::SetCurFase */
          st::fn_00401064(param_1->field_02AF,'\x0f',param_1->field_029F);
          /* ST_CALLSITE[00605A34]: CALL 0x004030bc; direct=004030BC STT3DSprC::ShowCurFase */
          st::fn_004030BC(param_1->field_02AF,'\x0f');
          if ((g_playSystem_00802A38->field_00E4 & 1) != 0) {
            param_1->field_029F = param_1->field_029F + 1;
          }
          if (param_1->field_02A3 <= (int)param_1->field_029F) {
            param_1->field_029F = 0;
            param_1->field_029E = 0;
            /* ST_CALLSITE[00605A76]: CALL 0x00404264; direct=00404264 STT3DSprC::StopShow */
            st::fn_00404264(param_1->field_02AF,0xf);
          }
        }
      }
      if (*(int *)(&DAT_007cee1c + *puVar1 * 4) <= param_1->field_0296) {
        /* ST_CALLSITE[00605A8E]: CALL 0x0040514b; direct=0040514B STExplosion::sub_00605780 */
        st::fn_0040514B(reinterpret_cast<STExplosion *>(param_1));
      }
    }
    return;
  }
  return;
}

// 00605B60 FUN_00605b60
#line 4 "decomp/ST.exe/functions/00605B60/decomp.c"
int __thiscall st::fn_00605B60(void *this,uint param_1,uint param_2,int *param_3,int param_4)

{
  void *this_00;
  int local_EAX_24;
  uint uVar1;
  int *piVar2;
  int iVar3;
  uint uVar4;
  uint uVar5;
  int iVar6;
  int iVar7;
  uint piVar8; /* split scalar lifetime from pointer-shaped SSA storage */
  STMessage *pSVar9;
  uint *puVar10;
  /* ST_PSEUDO[unresolved_register_input]: candidate live-in register: verify boundary, SEH/setjmp ABI, or convention */
  char in_stack_00000020;
  int local_ec [20];
  STMessage local_9c;
  uint local_7c;
  uint local_78 [5];
  uint local_64;
  int local_5c;
  uint local_58;
  uint local_54;
  uint local_50;
  int local_4c;
  uint local_48;
  int local_44;
  uint local_40;
  byte local_37;
  int local_36;
  int local_30;
  int local_2c;
  uint local_28; /* propagated scalar-only SSA alias */
  int local_24;
  uint local_20;
  uint local_1c;
  uint local_18;
  int local_14;
  undefined4 *local_10;
  uint local_c;
  int local_8;

  /* ST_CALLSITE[00605B78]: CALL 0x004049b7; direct=004049B7 LookupRecordByte */
  /* ST_PSEUDO[unresolved_register_input]: candidate live-in register: verify boundary, SEH/setjmp ABI, or convention */
  local_EAX_24 = st::fn_004049B7(in_stack_00000020);
  local_24 = (int)(byte)local_EAX_24;
  local_c = (uint)param_3 & 0xffff;
  uVar5 = (uint)param_3 >> 0x10;
  local_18 = param_2 & 0xffff;
  uVar1 = param_2 >> 0x10;
  local_20 = param_1 >> 0x10;

  local_2c = st::fn_006ACF0D(local_20,uVar1,uVar5,param_1 & 0xffff,local_18,local_c);

  st::fn_00404B0B(param_4,reinterpret_cast<undefined4 *>(&local_30),&local_7c,&local_1c,reinterpret_cast<undefined4 *>(&local_14));
  if (param_4 == 0x15) {
    local_7c = 0;
    local_1c = 0;
  }
  uVar4 = STField<int>(this,0x1c) * 0x41c64e6d + 0x3039;
  STField<uint>(this,0x1c) = uVar4;
  piVar8 = ((uVar4 >> 0x10) % (local_30 - 1U) + 2);
  local_28 = piVar8;
  /* ST_CALLSITE[00605C27]: CALL 0x00403d8c; direct=00403D8C STExplosionC::CreateGroupPart */
  piVar2 = STPointerBoundaryCast<int *>(st::fn_00403D8C(static_cast<STExplosionC *>(this),(int)piVar8));
  STField<int *>(this,0x269) = piVar2;
  if (st::machine_word_boundary_cast<uint>(piVar2) == piVar8) {
    if (0 < (int)piVar8) {
      piVar2 = local_ec;
      uint param_3_after_write = piVar8; /* compiler stack-slot lifetime split */
      do {
        uVar4 = STField<int>(this,0x1c) * 0x41c64e6d + 0x3039;
        STField<uint>(this,0x1c) = uVar4;
        param_3_after_write = ((int)param_3_after_write + -1);
        *piVar2 = (uVar4 >> 0x10) % 6 + 10;
        piVar2 = piVar2 + 1;
      } while (param_3_after_write != 0);
    }
    pSVar9 = &local_9c;
    for (iVar6 = 8; iVar6 != 0; iVar6 = iVar6 + -1) {
      pSVar9->unknown_00 = 0;
      pSVar9 = reinterpret_cast<STMessage *>(&pSVar9->unknown_04);
    }
    local_9c.id = MESS_ID_CREATE;
    local_8 = 0;
    if (0 < (int)piVar8) {
      auto param_3_after_write_2 = local_ec; /* compiler stack-slot lifetime split */
      local_10 = (undefined4 *)((int)this + 0x219);
      do {
        iVar6 = local_8;
        memset(local_78, 0, 0x46); /* compiler bulk-zero initialization */
        iVar7 = local_2c;
        local_78[0] = 100;
        local_64 = *param_3_after_write_2;
        local_78[2] = 0;
        local_78[3] = 0;
        if (local_64 < st::machine_word_boundary_cast<uint>(&DAT_0000000b)) {
          if ((byte)local_64 < 5) {
            local_37 = 1;
          }
          else {
            iVar3 = STField<int>(this,0x1c) * 0x41c64e6d + 0x3039;
            STField<int>(this,0x1c) = iVar3;
            local_37 = (byte)((uint)iVar3 >> 0x10) & 1;
          }
        }
        else {
          local_37 = 0;
        }
        if (local_24 == 0) {
          local_5c = local_14;
        }
        else {
          local_5c = local_24;
        }
        if (param_4 == 9) {
          local_5c = 4;
        }
        else if (param_4 == 0x15) {
          local_5c = 2;
        }
        local_36 = iVar6;
        if (local_2c != 0) {

          local_4c = st::fn_006C82A3((void *)local_64,st::storage_bit_cast<int>(static_cast<uint32_t>((uVar5 - local_c) * 10000)) / local_2c);

          uVar4 = st::fn_006AFF5B(local_4c);
          this_00 = (void *)(st::storage_bit_cast<int>(static_cast<uint32_t>(uVar4 * iVar7)) / 10000);
          if (this_00 == nullptr) {
            local_48 = 0;
          }
          else {

            local_48 = st::fn_006C8290(this_00,st::storage_bit_cast<int>(static_cast<uint32_t>((uVar1 - local_18) * 10000)) / (int)this_00);
          }
        }
        puVar10 = local_10;
        uVar4 = STField<int>(this,0x1c) * 0x41c64e6d + 0x3039;
        STField<uint>(this,0x1c) = uVar4;
        local_4c = local_4c + (-0x46 - (uVar4 >> 0x10) % 0x29);
        uVar4 = STField<int>(this,0x1c) * 0x41c64e6d + 0x3039;
        STField<uint>(this,0x1c) = uVar4;
        local_48 = local_48 + (0x14 - (uVar4 >> 0x10) % 0x29);
        local_58 = local_20;
        switch(local_64) {
        case 0:
        case 1:
        case 2:
          local_40 = 1000;
          uVar4 = STField<int>(this,0x1c) * 0x41c64e6d + 0x3039;
          STField<uint>(this,0x1c) = uVar4;
          local_44 = (uVar4 >> 0x10) % 3 + 6;
          break;
        case 3:
        case 4:
        case 5:
          local_40 = 0xfa;
          uVar4 = STField<int>(this,0x1c) * 0x41c64e6d + 0x3039;
          STField<uint>(this,0x1c) = uVar4;
          local_44 = (uVar4 >> 0x10 & 3) + 6;
          break;
        case 6:
        case 7:
        case 8:
        case 9:
          uVar4 = STField<int>(this,0x1c) * 0x41c64e6d + 0x3039;
          STField<uint>(this,0x1c) = uVar4;
          local_40 = 0x15e;
          local_44 = (uVar4 >> 0x10) % 5 + 6;
          break;
        case 10:
        case 0xb:
        case 0xc:
        case 0xd:
        case 0xe:
        case 0xf:
          local_40 = 0x1c2;
          uVar4 = STField<int>(this,0x1c) * 0x41c64e6d + 0x3039;
          STField<uint>(this,0x1c) = uVar4;
          local_44 = (uVar4 >> 0x10 & 3) + 9;
        }
        local_9c.arg0.ptr = local_78;
        local_54 = uVar1;
        local_50 = uVar5;
        /* ST_CALLSITE[00605EF3]: CALL 0x00405c9a; direct=00405C9A STParticleC::GetMessage */
        st::fn_00405C9A((STParticleC *)*local_10,&local_9c);
        param_3_after_write_2 = param_3_after_write_2 + 1;
        local_8 = local_8 + 1;
        local_10 = puVar10 + 1;
        piVar8 = local_28;
      } while (local_8 < (int)local_28);
    }
    return (int)piVar8;
  }
  return -1;
}

// 00606A50 FUN_00606a50
#line 4 "decomp/ST.exe/functions/00606A50/decomp.c"
/* [STSwitchEnumApplier] Switch target param_1 uses
   /SubmarineTitans/Recovered/Enums/Global_sub_00606A50_param_1Enum. Cases:
   CASE_1E=30;CASE_2D=45;CASE_3C=60;CASE_4B=75;CASE_5A=90;CASE_69=105;CASE_78=120;CASE_87=135;CASE_96=150;CASE_A5=165;CASE_C3=195;CASE_D2=210;CASE_E1=225;CASE_F0=240;CASE_FF=255;CASE_10E=270;CASE_11D=285;CASE_12C=300;CASE_13B=315;CASE_14A=330
    */

undefined4 __stdcall st::fn_00606A50(Global_sub_00606A50_param_1Enum param_1)

{
  if (0xb4 < (int)param_1) {
    switch(param_1) {
    case CASE_C3:
      goto switchD_00606a6e_caseD_a5;
    default:
switchD_00606a6e_caseD_0:
      return 0;
    case CASE_D2:
    case CASE_E1:
    case CASE_F0:
      return 5;
    case CASE_FF:
    case CASE_10E:
    case CASE_11D:
      return 6;
    case CASE_12C:
    case CASE_13B:
    case CASE_14A:
      return 7;
    }
  }
  if (param_1 != 0xb4) {
    switch(param_1) {
    default:
      goto switchD_00606a6e_caseD_0;
    case CASE_1E:
    case CASE_2D:
    case CASE_3C:
      return 1;
    case CASE_4B:
    case CASE_5A:
    case CASE_69:
      return 2;
    case CASE_78:
    case CASE_87:
    case CASE_96:
      return 3;
    case CASE_A5:
      break;
    }
  }
switchD_00606a6e_caseD_a5:
  return 4;
}

// 00606CD0 FUN_00606cd0
#line 4 "decomp/ST.exe/functions/00606CD0/decomp.c"
/* [STSwitchEnumApplier] Switch target param_1 uses
   /SubmarineTitans/Recovered/Enums/Global_sub_00606CD0_param_1Enum. Cases:
   CASE_32=50;CASE_33=51;CASE_34=52;CASE_35=53;CASE_36=54;CASE_37=55;CASE_38=56;CASE_39=57;CASE_3A=58;CASE_3B=59;CASE_3C=60;CASE_3D=61;CASE_3E=62;CASE_3F=63;CASE_40=64;CASE_41=65;CASE_42=66;CASE_43=67;CASE_44=68;CASE_45=69;CASE_46=70;CASE_47=71;CASE_48=72;CASE_49=73;CASE_4A=74;CASE_4B=75;CASE_4C=76;CASE_4D=77;CASE_4E=78;CASE_4F=79;CASE_50=80;CASE_51=81;CASE_52=82;CASE_53=83;CASE_54=84;CASE_55=85;CASE_56=86;CASE_57=87;CASE_58=88;CASE_59=89;CASE_5A=90;CASE_5B=91;CASE_5C=92;CASE_5D=93;CASE_5E=94;CASE_5F=95;CASE_60=96;CASE_61=97;CASE_62=98;CASE_63=99;CASE_64=100;CASE_65=101;CASE_66=102;CASE_67=103;CASE_68=104;CASE_69=105;CASE_6A=106;CASE_6B=107;CASE_6C=108;CASE_6D=109;CASE_6E=110;CASE_70=112;CASE_71=113;CASE_78=120
    */

undefined4
__stdcall st::fn_00606CD0(Global_sub_00606CD0_param_1Enum param_1,undefined4 *param_2,undefined4 *param_3,
            undefined4 *param_4,undefined4 *param_5)

{
  switch(param_1) {
  case CASE_32:
  case CASE_33:
  case CASE_34:
  case CASE_35:
  case CASE_37:
  case CASE_3B:
  case CASE_3C:
  case CASE_3D:
    *param_2 = 0xb;
    *param_3 = 5;
    *param_4 = 6;
    *param_5 = 1;
    return 0xbe;
  case CASE_36:
  case CASE_38:
  case CASE_39:
  case CASE_3A:
    *param_2 = 5;
    *param_3 = 2;
    *param_4 = 3;
    *param_5 = 1;
    return 100;
  case CASE_3E:
  case CASE_3F:
  case CASE_40:
  case CASE_42:
  case CASE_44:
  case CASE_45:
    *param_2 = 5;
    *param_3 = 2;
    *param_4 = 3;
    *param_5 = 1;
    return 100;
  case CASE_41:
  case CASE_43:
    *param_2 = 10;
    *param_3 = 4;
    *param_4 = 5;
    *param_5 = 1;
    return 0xbe;
  case CASE_46:
  case CASE_47:
  case CASE_49:
  case CASE_4A:
  case CASE_4B:
  case CASE_4C:
  case CASE_4E:
  case CASE_4F:
  case CASE_50:
  case CASE_51:
    *param_2 = 5;
    *param_3 = 2;
    *param_4 = 3;
    *param_5 = 2;
    return 100;
  case CASE_48:
  case CASE_4D:
  case CASE_52:
  case CASE_78:
    *param_2 = 0xb;
    *param_3 = 4;
    *param_4 = 6;
    *param_5 = 2;
    return 0xbe;
  case CASE_53:
  case CASE_5C:
  case CASE_5D:
  case CASE_63:
  case CASE_64:
  case CASE_6E:
    *param_2 = 4;
    *param_3 = 2;
    *param_4 = 3;
    *param_5 = 3;
    return 0xbe;
  case CASE_54:
  case CASE_55:
  case CASE_56:
  case CASE_57:
  case CASE_58:
  case CASE_59:
  case CASE_5A:
  case CASE_5E:
  case CASE_61:
  case CASE_65:
  case CASE_66:
  case CASE_67:
  case CASE_68:
  case CASE_69:
  case CASE_6A:
  case CASE_6B:
  case CASE_6C:
  case CASE_70:
  case CASE_71:
    *param_2 = 3;
    *param_3 = 0;
    *param_4 = 3;
    *param_5 = 3;
    return 0x5a;
  case CASE_5B:
  case CASE_5F:
  case CASE_60:
  case CASE_62:
  case CASE_6D:
    *param_2 = 3;
    *param_3 = 1;
    *param_4 = 3;
    *param_5 = 3;
    return 0x78;
  default:
    *param_2 = 5;
    *param_3 = 2;
    *param_4 = 3;
    *param_5 = 2;
    return 100;
  }
}

// 00606FD0 FUN_00606fd0
#line 4 "decomp/ST.exe/functions/00606FD0/decomp.c"
/* [STSwitchEnumApplier] Switch target param_1 uses
   /SubmarineTitans/Recovered/Enums/Global_sub_00606FD0_param_1Enum. Cases:
   CASE_1=1;CASE_2=2;CASE_3=3;CASE_4=4;CASE_5=5;CASE_6=6;CASE_7=7;CASE_8=8;CASE_A=10;CASE_B=11;CASE_C=12;CASE_D=13;CASE_E=14;CASE_F=15;CASE_10=16;CASE_11=17;CASE_12=18;CASE_13=19;CASE_14=20;CASE_15=21;CASE_16=22;CASE_17=23;CASE_18=24
    */

undefined4
__stdcall st::fn_00606FD0(Global_sub_00606FD0_param_1Enum param_1,undefined4 *param_2,undefined4 *param_3,
            undefined4 *param_4,undefined4 *param_5)

{
  switch(param_1) {
  case CASE_1:
    *param_2 = 4;
    *param_3 = 0;
    *param_4 = 5;
    *param_5 = 1;
    return 0x50;
  case CASE_2:
    *param_2 = 6;
    *param_3 = 2;
    *param_4 = 3;
    *param_5 = 1;
    return 0x78;
  case CASE_3:
  case CASE_4:
  case CASE_6:
  case CASE_7:
  case CASE_8:
  case CASE_C:
    *param_2 = 7;
    *param_3 = 3;
    *param_4 = 5;
    *param_5 = 1;
    return 0xd2;
  case CASE_5:
  case CASE_A:
  case CASE_B:
    *param_2 = 7;
    *param_3 = 2;
    *param_4 = 3;
    *param_5 = 1;
    return 0xb4;
  default:
    *param_2 = 6;
    *param_3 = 2;
    *param_4 = 3;
    *param_5 = 2;
    return 0x28;
  case CASE_D:
  case CASE_E:
    *param_2 = 6;
    *param_3 = 2;
    *param_4 = 3;
    *param_5 = 2;
    return 0x78;
  case CASE_F:
  case CASE_11:
  case CASE_12:
  case CASE_13:
  case CASE_14:
  case CASE_15:
  case CASE_16:
  case CASE_18:
    *param_2 = 7;
    *param_3 = 3;
    *param_4 = 5;
    *param_5 = 2;
    return 0xd2;
  case CASE_10:
  case CASE_17:
    *param_2 = 6;
    *param_3 = 2;
    *param_4 = 3;
    *param_5 = 2;
    return 0xb4;
  }
}

// 00607200 FUN_00607200
#line 4 "decomp/ST.exe/functions/00607200/decomp.c"
int __thiscall
st::fn_00607200(void *this,int param_1,int param_2,int param_3,Global_sub_00606CD0_param_1Enum param_4)

{
  int local_EAX_23;
  uint uVar1;
  int iVar2;
  int iVar3;
  uint *puVar4;
  uint uVar5;
  uint uVar6;
  int iVar7;
  STMessage *pSVar9;
  uint *puVar10;
  /* ST_PSEUDO[unresolved_register_input]: candidate live-in register: verify boundary, SEH/setjmp ABI, or convention */
  char in_stack_00000020;
  uint local_10c [20];
  STMessage local_bc;
  int local_9c [8];
  int local_7c;
  int local_78;
  uint local_74;
  uint local_70;
  int local_6c;
  uint local_68 [5];
  uint local_54;
  Global_sub_00606CD0_param_1Enum local_50;
  int local_4c;
  int local_48;
  int local_44;
  int local_40;
  uint local_3c;
  uint local_38;
  uint local_34;
  uint local_30;
  uint local_2c;
  byte local_27;
  int local_26;
  undefined4 *local_20;
  int local_1c;
  uint *local_18;
  int local_14;
  int local_10;
  int local_c;
  int local_8;

  /* ST_CALLSITE[00607217]: CALL 0x004049b7; direct=004049B7 LookupRecordByte */
  /* ST_PSEUDO[unresolved_register_input]: candidate live-in register: verify boundary, SEH/setjmp ABI, or convention */
  local_EAX_23 = st::fn_004049B7(in_stack_00000020);
  local_10 = (int)(byte)local_EAX_23;
  local_14 = st::fn_00401221(param_4,reinterpret_cast<undefined4 *>(&local_6c),reinterpret_cast<undefined4 *>(&local_78),reinterpret_cast<undefined4 *>(&local_1c),reinterpret_cast<undefined4 *>(&local_7c));
  uVar1 = STField<int>(this,0x1c) * 0x41c64e6d + 0x3039;
  STField<uint>(this,0x1c) = uVar1;
  iVar7 = (uVar1 >> 0x10) % (local_6c + 1U) + 9;
  local_c = iVar7;
  /* ST_CALLSITE[00607269]: CALL 0x00403d8c; direct=00403D8C STExplosionC::CreateGroupPart */
  iVar2 = st::fn_00403D8C(static_cast<STExplosionC *>(this),iVar7);
  STField<int>(this,0x269) = iVar2;
  if (iVar2 != iVar7) {
    return -1;
  }
  memset(local_9c, 0, 0x20); /* compiler bulk-zero initialization */
  local_8 = 0;
  if (0 < local_78) {
    puVar4 = local_10c;
    local_8 = local_78;
    iVar7 = local_78;
    do {
      uVar1 = STField<int>(this,0x1c) * 0x41c64e6d + 0x3039;
      STField<uint>(this,0x1c) = uVar1;
      uVar1 = (uVar1 >> 0x10) % 7;
      if (0 < local_9c[uVar1]) {
        iVar3 = 0;
        do {
          if (6 < iVar3) break;
          uVar1 = uVar1 + 1;
          if (6 < (int)uVar1) {
            uVar1 = 0;
          }
          iVar3 = iVar3 + 1;
        } while (local_9c[uVar1] != 0);
      }
      iVar3 = local_9c[uVar1];
      *puVar4 = uVar1;
      local_9c[uVar1] = iVar3 + 1;
      if (local_10 == 1) {
        uVar1 = uVar1 | 0x800;
LAB_0060731e:
        *puVar4 = uVar1;
      }
      else {
        if (local_10 == 2) {
          uVar1 = uVar1 | 0x200;
          goto LAB_0060731e;
        }
        if (local_10 == 3) {
          uVar1 = uVar1 | 0x4000;
          goto LAB_0060731e;
        }
      }
      puVar4 = puVar4 + 1;
      iVar7 = iVar7 + -1;
    } while (iVar7 != 0);
  }
  iVar7 = 0;
  if (0 < local_1c) {
    puVar4 = local_10c + local_8;
    do {
      iVar3 = local_10;
      if (local_8 == local_c) break;
      *puVar4 = 0;
      if (iVar3 == 1) {
        uVar1 = STField<int>(this,0x1c) * 0x41c64e6d + 0x3039;
        STField<uint>(this,0x1c) = uVar1;
        /* ST_PSEUDO[packed_or_unaligned_piece]: expected named packed member, bit extract/compose, or unaligned load */
        uVar1 = (uint)CONCAT11(8,(char)((uVar1 >> 0x10) % 9) + '\a');
LAB_0060740b:
        *puVar4 = uVar1;
      }
      else {
        if (iVar3 == 2) {
          uVar1 = STField<int>(this,0x1c) * 0x41c64e6d + 0x3039;
          STField<uint>(this,0x1c) = uVar1;
          /* ST_PSEUDO[packed_or_unaligned_piece]: expected named packed member, bit extract/compose, or unaligned load */
          uVar1 = (uint)CONCAT11(2,(char)((uVar1 >> 0x10) % 9) + '\a');
          goto LAB_0060740b;
        }
        if (iVar3 == 3) {
          uVar1 = STField<int>(this,0x1c) * 0x41c64e6d + 0x3039;
          STField<uint>(this,0x1c) = uVar1;
          if ((uVar1 & 0x30000) != 0) {
            uVar1 = STField<int>(this,0x1c) * 0x41c64e6d + 0x3039;
            STField<uint>(this,0x1c) = uVar1;
            /* ST_PSEUDO[packed_or_unaligned_piece]: expected named packed member, bit extract/compose, or unaligned load */
            uVar1 = (uint)CONCAT11(0x20,(char)((uVar1 >> 0x10) % 5) + '\x05');
            goto LAB_0060740b;
          }
          iVar3 = uVar1 * 0x41c64e6d + 0x3039;
          STField<int>(this,0x1c) = iVar3;
          *puVar4 = (uint)CONCAT11(0x40,((byte)((uint)iVar3 >> 0x10) & 1) + 7);
        }
      }
      puVar4 = puVar4 + 1;
      local_8 = local_8 + 1;
      iVar7 = iVar7 + 1;
    } while (iVar7 < local_1c);
  }
  iVar7 = 0;
  puVar4 = local_10c + local_8;
  do {
    if (local_8 == local_c) break;
    if (local_10 == 3) {
      uVar1 = STField<int>(this,0x1c) * 0x41c64e6d + 0x3039;
      STField<uint>(this,0x1c) = uVar1;
      if ((uVar1 >> 0x10) % 3 != 0) {
        uVar1 = STField<int>(this,0x1c) * 0x41c64e6d + 0x3039;
        STField<uint>(this,0x1c) = uVar1;
        /* ST_PSEUDO[packed_or_unaligned_piece]: expected named packed member, bit extract/compose, or unaligned load */
        uVar1 = (uint)CONCAT11(0x10,(char)((ulonglong)(uVar1 >> 0x10) % 3));
        goto LAB_006074c8;
      }
      iVar3 = STField<int>(this,0x1c) * 0x41c64e6d + 0x3039;
      STField<int>(this,0x1c) = iVar3;
      *puVar4 = (uint)CONCAT11(0x20,((byte)((uint)iVar3 >> 0x10) & 3) + 6);
    }
    else {
      uVar1 = STField<int>(this,0x1c) * 0x41c64e6d + 0x3039;
      STField<uint>(this,0x1c) = uVar1;
      uVar1 = (uVar1 >> 0x10) % 7 + 9;
LAB_006074c8:
      *puVar4 = uVar1;
    }
    puVar4 = puVar4 + 1;
    local_8 = local_8 + 1;
    iVar7 = iVar7 + 1;
  } while (iVar7 < 0x14);
  pSVar9 = &local_bc;
  for (iVar7 = 8; iVar7 != 0; iVar7 = iVar7 + -1) {
    pSVar9->unknown_00 = 0;
    pSVar9 = reinterpret_cast<STMessage *>(&pSVar9->unknown_04);
  }
  local_bc.id = MESS_ID_CREATE;
  local_8 = 0;
  if (0 < local_c) {
    local_18 = local_10c;
    local_20 = (undefined4 *)((int)this + 0x219);
    do {
      iVar7 = local_8;
      memset(local_68, 0, 0x46); /* compiler bulk-zero initialization */
      local_68[2] = 0;
      local_68[3] = 0;
      local_54 = *local_18;
      local_68[0] = 100;
      local_50 = param_4;
      if ((byte)local_54 < 0xb) {
        if ((byte)local_54 < 5) {
          local_27 = 1;
        }
        else {
          iVar3 = STField<int>(this,0x1c) * 0x41c64e6d + 0x3039;
          STField<int>(this,0x1c) = iVar3;
          local_27 = (byte)((uint)iVar3 >> 0x10) & 1;
        }
      }
      else {
        local_27 = 0;
      }
      uVar1 = STField<int>(this,0x1c) * 0x41c64e6d + 0x3039;
      STField<uint>(this,0x1c) = uVar1;
      local_38 = (uVar1 >> 0x10) % 0x169;
      if (local_10 == 0) {
        local_4c = local_7c;
      }
      else {
        local_4c = local_10;
      }
      local_26 = iVar7;
      if ((iVar7 < 6) || (iVar7 % 3 != 0)) {
        local_74 = st::fn_006AFF5B(local_38);
        local_70 = st::fn_006AFF50(local_38);
        uVar5 = STField<int>(this,0x1c) * 0x41c64e6d + 0x3039;
        STField<uint>(this,0x1c) = uVar5;
        uVar1 = (st::storage_bit_cast<int>(static_cast<uint32_t>(local_14 + (local_14 >> 0x1f & 7U))) >> 3) + 1;
        uVar6 = st::storage_bit_cast<int>(static_cast<uint32_t>(((uVar5 >> 0x10) % uVar1 + local_14 / 2) * local_70)) / 10000;
        uVar5 = STField<int>(this,0x1c) * 0x41c64e6d + 0x3039;
        STField<uint>(this,0x1c) = uVar5;
        uVar1 = st::storage_bit_cast<int>(static_cast<uint32_t>(((uVar5 >> 0x10) % uVar1 + local_14 / 2) * local_74)) / 10000;
        uVar5 = STField<int>(this,0x1c) * 0x41c64e6d + 0x3039;
        STField<uint>(this,0x1c) = uVar5;
        local_3c = (uVar5 >> 0x10) % 0x29;
        iVar7 = 0x14;
      }
      else {
        st::fn_006AFF5B(local_38);
        st::fn_006AFF50(local_38);
        uVar5 = STField<int>(this,0x1c) * 0x41c64e6d + 0x3039;
        STField<uint>(this,0x1c) = uVar5;
        uVar1 = (st::storage_bit_cast<int>(static_cast<uint32_t>(local_14 + (local_14 >> 0x1f & 7U))) >> 3) + 1;
        uVar6 = (uVar5 >> 0x10) % uVar1;
        uVar5 = uVar5 * 0x41c64e6d + 0x3039;
        STField<uint>(this,0x1c) = uVar5;
        uVar1 = (uVar5 >> 0x10) % uVar1;
        uVar5 = STField<int>(this,0x1c) * 0x41c64e6d + 0x3039;
        STField<uint>(this,0x1c) = uVar5;
        local_3c = (uVar5 >> 0x10) % 0x1f;
        iVar7 = 0x82;
      }
      puVar10 = local_20;
      local_44 = uVar1 + param_2;
      local_48 = uVar6 + param_1;
      local_3c = iVar7 - local_3c;
      uVar1 = STField<int>(this,0x1c) * 0x41c64e6d + 0x3039;
      local_40 = param_3;
      STField<uint>(this,0x1c) = uVar1;
      local_2c = uVar1 >> 0x10 & 7;
      switch(local_54) {
      case 0:
      case 1:
      case 2:
        uVar1 = STField<int>(this,0x1c) * 0x41c64e6d + 0x3039;
        STField<uint>(this,0x1c) = uVar1;
        local_30 = 0x7d;
        local_34 = (uVar1 >> 0x10) % 3;
        break;
      case 3:
      case 4:
      case 5:
        local_30 = 0x87;
        uVar1 = STField<int>(this,0x1c) * 0x41c64e6d + 0x3039;
        STField<uint>(this,0x1c) = uVar1;
        local_34 = (uVar1 >> 0x10 & 3) + 1;
        break;
      case 6:
      case 7:
      case 8:
      case 9:
        uVar1 = STField<int>(this,0x1c) * 0x41c64e6d + 0x3039;
        STField<uint>(this,0x1c) = uVar1;
        local_30 = 0x91;
        local_34 = (uVar1 >> 0x10) % 5;
        break;
      case 10:
      case 0xb:
      case 0xc:
      case 0xd:
      case 0xe:
      case 0xf:
        local_30 = 0x96;
        uVar1 = STField<int>(this,0x1c) * 0x41c64e6d + 0x3039;
        STField<uint>(this,0x1c) = uVar1;
        local_34 = (uVar1 >> 0x10) % 3 + 4;
      }
      iVar7 = (local_3c ^ (int)local_3c >> 0x1f) - ((int)local_3c >> 0x1f);
      if (iVar7 < 0x14) {
        if (iVar7 < 10) {
          local_34 = local_34 + 5;
          local_40 = param_3 + 0x5a;
        }
        else {
          local_34 = local_34 + 3;
          local_40 = param_3 + 0x50;
        }
      }
      local_bc.arg0.ptr = local_68;
      /* ST_CALLSITE[00607854]: CALL 0x00405c9a; direct=00405C9A STParticleC::GetMessage */
      st::fn_00405C9A((STParticleC *)*local_20,&local_bc);
      local_8 = local_8 + 1;
      local_18 = local_18 + 1;
      local_20 = puVar10 + 1;
    } while (local_8 < local_c);
  }
  return local_c;
}

// 00607A60 FUN_00607a60
#line 4 "decomp/ST.exe/functions/00607A60/decomp.c"
int __thiscall st::fn_00607A60(void *this,int param_1,int param_2,int param_3)

{
  int iVar1;
  int local_EAX_23;
  int iVar2;
  uint uVar2;
  int iVar3;
  int iVar4;
  int *piVar5;
  STMessage *pSVar6;
  uint *puVar7;
  /* ST_PSEUDO[unresolved_register_input]: candidate live-in register: verify boundary, SEH/setjmp ABI, or convention */
  char in_stack_00000020;
  int local_d0 [20];
  STMessage local_80;
  uint local_60 [5];
  int local_4c;
  int local_44;
  int local_40;
  int local_3c;
  int local_38;
  int local_34;
  uint local_30;
  uint local_2c;
  uint local_28;
  byte local_1f;
  int local_1e;
  undefined4 *local_18;
  int local_14;
  int *local_10;
  int local_c;
  int local_8;

  /* ST_CALLSITE[00607A77]: CALL 0x004049b7; direct=004049B7 LookupRecordByte */
  /* ST_PSEUDO[unresolved_register_input]: candidate live-in register: verify boundary, SEH/setjmp ABI, or convention */
  local_EAX_23 = st::fn_004049B7(in_stack_00000020);
  local_14 = (int)(byte)local_EAX_23;
  uVar2 = STField<int>(this,0x1c) * 0x41c64e6d + 0x3039;
  STField<uint>(this,0x1c) = uVar2;
  iVar4 = (uVar2 >> 0x10) % 0xb + 9;
  local_c = iVar4;
  /* ST_CALLSITE[00607AAD]: CALL 0x00403d8c; direct=00403D8C STExplosionC::CreateGroupPart */
  iVar2 = st::fn_00403D8C(static_cast<STExplosionC *>(this),iVar4);
  STField<int>(this,0x269) = iVar2;
  if (iVar2 != iVar4) {
    return -1;
  }
  iVar3 = 0;
  piVar5 = local_d0;
  do {
    if (iVar3 == iVar4) break;
    uVar2 = STField<int>(this,0x1c) * 0x41c64e6d + 0x3039;
    STField<uint>(this,0x1c) = uVar2;
    iVar3 = iVar3 + 1;
    *piVar5 = (uVar2 >> 0x10) % 5 + 5;
    iVar4 = local_c;
    piVar5 = piVar5 + 1;
  } while (iVar3 < 5);
  local_8 = 0;
  piVar5 = local_d0 + iVar3;
  do {
    iVar1 = local_c;
    if (iVar3 == iVar4) break;
    uVar2 = STField<int>(this,0x1c) * 0x41c64e6d + 0x3039;
    STField<uint>(this,0x1c) = uVar2;
    iVar3 = iVar3 + 1;
    *piVar5 = (uVar2 >> 0x10) % 7 + 9;
    local_8 = local_8 + 1;
    iVar4 = iVar1;
    piVar5 = piVar5 + 1;
  } while (local_8 < 0x14);
  if ((local_14 < 2) || (2 < local_14)) {
    local_14 = 1;
  }
  local_8 = 0;
  pSVar6 = &local_80;
  for (iVar3 = 8; iVar3 != 0; iVar3 = iVar3 + -1) {
    pSVar6->unknown_00 = 0;
    pSVar6 = reinterpret_cast<STMessage *>(&pSVar6->unknown_04);
  }
  local_80.id = MESS_ID_CREATE;
  if (0 < iVar4) {
    local_10 = local_d0;
    local_18 = (undefined4 *)((int)this + 0x219);
    do {
      iVar4 = local_8;
      memset(local_60, 0, 0x46); /* compiler bulk-zero initialization */
      puVar7 = local_18;
      local_60[2] = 0;
      local_60[3] = 0;
      local_60[0] = 100;
      local_1e = iVar4;
      local_4c = *local_10;
      if ((byte)local_4c < 0xb) {
        if ((byte)local_4c < 5) {
          local_1f = 1;
        }
        else {
          iVar4 = STField<int>(this,0x1c) * 0x41c64e6d + 0x3039;
          STField<int>(this,0x1c) = iVar4;
          local_1f = (byte)((uint)iVar4 >> 0x10) & 1;
        }
      }
      else {
        local_1f = 0;
      }
      iVar4 = STField<int>(this,0x1c) * 0x41c64e6d + 0x3039;
      local_44 = local_14;
      STField<int>(this,0x1c) = iVar4;
      uVar2 = iVar4 * 0x41c64e6d + 0x3039;
      STField<uint>(this,0x1c) = uVar2;
      local_38 = (param_3 - (uVar2 >> 0x10) % 0xb5) + 0x5a;
      uVar2 = STField<int>(this,0x1c) * 0x41c64e6d + 0x3039;
      STField<uint>(this,0x1c) = uVar2;
      local_40 = (param_1 - (uVar2 >> 0x10) % 0x29) + 0x14;
      uVar2 = STField<int>(this,0x1c) * 0x41c64e6d + 0x3039;
      STField<uint>(this,0x1c) = uVar2;
      local_3c = (param_2 - (uVar2 >> 0x10) % 0x29) + 0x14;
      uVar2 = STField<int>(this,0x1c) * 0x41c64e6d + 0x3039;
      STField<uint>(this,0x1c) = uVar2;
      local_30 = (uVar2 >> 0x10) % 0x169;
      uVar2 = STField<int>(this,0x1c) * 0x41c64e6d + 0x3039;
      STField<uint>(this,0x1c) = uVar2;
      local_34 = 0xf - (uVar2 >> 0x10) % 0x1f;
      switch(local_4c) {
      case 0:
      case 1:
      case 2:
        uVar2 = STField<int>(this,0x1c) * 0x41c64e6d + 0x3039;
        STField<uint>(this,0x1c) = uVar2;
        local_28 = 0x7d;
        local_2c = (uVar2 >> 0x10) % 3;
        break;
      case 3:
      case 4:
      case 5:
        local_28 = 0x87;
        uVar2 = STField<int>(this,0x1c) * 0x41c64e6d + 0x3039;
        STField<uint>(this,0x1c) = uVar2;
        local_2c = (uVar2 >> 0x10 & 3) + 2;
        break;
      case 6:
      case 7:
      case 8:
      case 9:
        uVar2 = STField<int>(this,0x1c) * 0x41c64e6d + 0x3039;
        STField<uint>(this,0x1c) = uVar2;
        local_28 = 0x91;
        local_2c = (uVar2 >> 0x10) % 5 + 3;
        break;
      case 10:
      case 0xb:
      case 0xc:
      case 0xd:
      case 0xe:
      case 0xf:
        local_28 = 0x96;
        uVar2 = STField<int>(this,0x1c) * 0x41c64e6d + 0x3039;
        STField<uint>(this,0x1c) = uVar2;
        local_2c = (uVar2 >> 0x10 & 3) + 5;
      }
      local_80.arg0.ptr = local_60;
      /* ST_CALLSITE[00607D90]: CALL 0x00405c9a; direct=00405C9A STParticleC::GetMessage */
      st::fn_00405C9A((STParticleC *)*local_18,&local_80);
      local_10 = local_10 + 1;
      local_8 = local_8 + 1;
      local_18 = puVar7 + 1;
      iVar4 = local_c;
    } while (local_8 < local_c);
  }
  return iVar4;
}

// 00607EE0 FUN_00607ee0
#line 4 "decomp/ST.exe/functions/00607EE0/decomp.c"
/* [STSwitchEnumApplier] Switch target param_1 uses
   /SubmarineTitans/Recovered/Enums/Global_sub_00607EE0_param_1Enum. Cases:
   CASE_1=1;CASE_2=2;CASE_3=3;CASE_4=4;CASE_5=5;CASE_6=6;CASE_7=7;CASE_8=8;CASE_9=9;CASE_A=10;CASE_B=11;CASE_C=12;CASE_D=13;CASE_E=14;CASE_F=15;CASE_10=16;CASE_11=17;CASE_12=18;CASE_13=19;CASE_14=20;CASE_15=21;CASE_16=22;CASE_17=23;CASE_18=24;CASE_19=25;CASE_1A=26;CASE_1B=27;CASE_1C=28;CASE_1D=29;CASE_1E=30;CASE_1F=31;CASE_20=32;CASE_21=33;CASE_22=34;CASE_23=35;CASE_24=36;CASE_26=38;CASE_27=39;CASE_28=40;CASE_2B=43;CASE_FD=253;CASE_FE=254

   [STPrototypeApplier] Propagated parameter 1.
   Evidence: complete offset-zero output stores: addresses=39, nulls=0; 00607F17 MOV dword ptr
   [EAX],0x7cee70 | 00607F6E MOV dword ptr [ECX],0x7cee98 | 00607FA2 MOV dword ptr [ECX],0x7ceec0 |
   00607FD6 MOV dword ptr [ECX],0x7ceee8 | 0060800A MOV dword ptr [ECX],0x7cef10 | 0060803E MOV
   dword ptr [ECX],0x7cef38 | 00608072 MOV dword ptr [ECX],0x7cef60 | 006080A6 MOV dword ptr
   [ECX],0x7cef88 | 006080CF MOV dword ptr [ECX],0x7cefb0 | 00608103 MOV dword ptr [ECX],0x7cefd8 |
   00608137 MOV dword ptr [ECX],0x7cf000 | 0060816B MOV dword ptr [ECX],0x7cf028 | 0060819F MOV
   dword ptr [ECX],0x7cf050 | 006081D3 MOV dword ptr [ECX],0x7cf078 | 00608207 MOV dword ptr
   [ECX],0x7cf0a0 | 0060823B MOV dword ptr [ECX],0x7cf0c8 | 0060826F MOV dword ptr [ECX],0x7cf0f0 |
   006082A3 MOV dword ptr [ECX],0x7cf118 | 006082D7 MOV dword ptr [ECX],0x7cf140 | 0060830B MOV
   dword ptr [ECX],0x7cf168 | 0060833F MOV dword ptr [ECX],0x7cf190 | 00608373 MOV dword ptr
   [ECX],0x7cf1b8 | 006083A7 MOV dword ptr [ECX],0x7cf1e0 | 006083F2 MOV dword ptr [ECX],0x7cf230 |
   00608426 MOV dword ptr [ECX],0x7cf258 | 0060845A MOV dword ptr [ECX],0x7cf280 | 0060848E MOV
   dword ptr [ECX],0x7cf2a8 | 006084C2 MOV dword ptr [ECX],0x7cf2d0 | 006084F6 MOV dword ptr
   [ECX],0x7cf2f8 | 0060852A MOV dword ptr [ECX],0x7cf320 | 0060855E MOV dword ptr [ECX],0x7cf348 |
   00608592 MOV dword ptr [ECX],0x7cf370 | 006085C6 MOV dword ptr [ECX],0x7cf398 | 006085FA MOV
   dword ptr [ECX],0x7cf3c0 | 0060862E MOV dword ptr [ECX],0x7cf3e8 | 00608679 MOV dword ptr
   [ECX],0x7cee70 | 006086AD MOV dword ptr [ECX],0x7cf050 | 006086E1 MOV dword ptr [ECX],0x7cf3c0 |
   00608715 MOV dword ptr [ECX],0x7cf208 */

undefined4
__stdcall st::fn_00607EE0(Global_sub_00607EE0_param_1Enum param_1,void **param_2,undefined4 *param_3,
            undefined4 *param_4,undefined4 *param_5,undefined4 *param_6)

{
  *param_6 = 0xffffffff;
  switch(param_1) {
  case CASE_1:
    *param_2 = &DAT_007cee70;
    *param_3 = 4;
    *param_4 = 0;
    *param_5 = 5;
    *param_6 = 1;
    return 0x50;
  case CASE_2:
    *param_3 = 6;
    *param_4 = 0;
    *param_5 = 4;
    *param_6 = 1;
    *param_2 = &DAT_007cee98;
    return 0x78;
  case CASE_3:
    *param_3 = 7;
    *param_4 = 2;
    *param_5 = 5;
    *param_6 = 1;
    *param_2 = &DAT_007ceec0;
    return 0xd2;
  case CASE_4:
    *param_3 = 7;
    *param_4 = 2;
    *param_5 = 5;
    *param_6 = 1;
    *param_2 = &DAT_007ceee8;
    return 0xd2;
  case CASE_5:
    *param_3 = 7;
    *param_4 = 2;
    *param_5 = 4;
    *param_6 = 1;
    *param_2 = &DAT_007cef10;
    return 0xb4;
  case CASE_6:
    *param_3 = 7;
    *param_4 = 2;
    *param_5 = 5;
    *param_6 = 1;
    *param_2 = &DAT_007cef38;
    return 0xd2;
  case CASE_7:
    *param_3 = 7;
    *param_4 = 2;
    *param_5 = 6;
    *param_6 = 1;
    *param_2 = &DAT_007cef60;
    return 0xd2;
  case CASE_8:
    *param_3 = 7;
    *param_4 = 2;
    *param_5 = 6;
    *param_6 = 1;
    *param_2 = &DAT_007cef88;
    return 0xd2;
  case CASE_9:
    *param_3 = 5;
    *param_4 = 0;
    *param_5 = 0;
    *param_2 = &DAT_007cefb0;
    return 0;
  case CASE_A:
    *param_3 = 7;
    *param_4 = 2;
    *param_5 = 3;
    *param_6 = 1;
    *param_2 = &DAT_007cefd8;
    return 0xb4;
  case CASE_B:
    *param_3 = 7;
    *param_4 = 2;
    *param_5 = 4;
    *param_6 = 1;
    *param_2 = &DAT_007cf000;
    return 0xb4;
  case CASE_C:
    *param_3 = 7;
    *param_4 = 2;
    *param_5 = 5;
    *param_6 = 1;
    *param_2 = &DAT_007cf028;
    return 0xd2;
  case CASE_D:
    *param_3 = 6;
    *param_4 = 1;
    *param_5 = 4;
    *param_6 = 2;
    *param_2 = &DAT_007cf050;
    return 0x78;
  case CASE_E:
    *param_3 = 6;
    *param_4 = 0;
    *param_5 = 5;
    *param_6 = 2;
    *param_2 = &DAT_007cf078;
    return 0x78;
  case CASE_F:
    *param_3 = 7;
    *param_4 = 1;
    *param_5 = 5;
    *param_6 = 2;
    *param_2 = &DAT_007cf0a0;
    return 0xd2;
  case CASE_10:
    *param_3 = 6;
    *param_4 = 2;
    *param_5 = 3;
    *param_6 = 2;
    *param_2 = &DAT_007cf0c8;
    return 0xb4;
  case CASE_11:
    *param_3 = 7;
    *param_4 = 2;
    *param_5 = 5;
    *param_6 = 2;
    *param_2 = &DAT_007cf0f0;
    return 0xd2;
  case CASE_12:
    *param_3 = 7;
    *param_4 = 2;
    *param_5 = 5;
    *param_6 = 2;
    *param_2 = &DAT_007cf118;
    return 0xd2;
  case CASE_13:
    *param_3 = 7;
    *param_4 = 2;
    *param_5 = 5;
    *param_6 = 2;
    *param_2 = &DAT_007cf140;
    return 0xd2;
  case CASE_14:
    *param_3 = 7;
    *param_4 = 2;
    *param_5 = 5;
    *param_6 = 2;
    *param_2 = &DAT_007cf168;
    return 0xd2;
  case CASE_15:
    *param_3 = 7;
    *param_4 = 0;
    *param_5 = 3;
    *param_6 = 2;
    *param_2 = &DAT_007cf190;
    return 0xd2;
  case CASE_16:
    *param_3 = 7;
    *param_4 = 2;
    *param_5 = 5;
    *param_6 = 2;
    *param_2 = &DAT_007cf1b8;
    return 0xd2;
  case CASE_17:
    *param_3 = 6;
    *param_4 = 2;
    *param_5 = 4;
    *param_6 = 2;
    *param_2 = &DAT_007cf1e0;
    return 0xb4;
  case CASE_18:
    *param_3 = 7;
    *param_4 = 2;
    break;
  case CASE_19:
    *param_3 = 3;
    *param_4 = 1;
    *param_5 = 4;
    *param_6 = 3;
    *param_2 = &DAT_007cf230;
    return 0xb4;
  case CASE_1A:
    *param_3 = 4;
    *param_4 = 2;
    *param_5 = 5;
    *param_6 = 3;
    *param_2 = &DAT_007cf258;
    return 0xaa;
  case CASE_1B:
    *param_3 = 4;
    *param_4 = 3;
    *param_5 = 4;
    *param_6 = 3;
    *param_2 = &DAT_007cf280;
    return 0xd2;
  case CASE_1C:
    *param_3 = 3;
    *param_4 = 0;
    *param_5 = 3;
    *param_6 = 3;
    *param_2 = &DAT_007cf2a8;
    return 0x96;
  case CASE_1D:
    *param_3 = 4;
    *param_4 = 4;
    *param_5 = 3;
    *param_6 = 3;
    *param_2 = &DAT_007cf2d0;
    return 200;
  case CASE_1E:
    *param_3 = 3;
    *param_4 = 0;
    *param_5 = 2;
    *param_6 = 3;
    *param_2 = &DAT_007cf2f8;
    return 0x8c;
  case CASE_1F:
    *param_3 = 4;
    *param_4 = 3;
    *param_5 = 5;
    *param_6 = 3;
    *param_2 = &DAT_007cf320;
    return 0xd2;
  case CASE_20:
  case CASE_2B:
    *param_3 = 4;
    *param_4 = 1;
    *param_5 = 5;
    *param_6 = 3;
    *param_2 = &DAT_007cf348;
    return 0xaf;
  case CASE_21:
    *param_3 = 4;
    *param_4 = 2;
    *param_5 = 5;
    *param_6 = 3;
    *param_2 = &DAT_007cf370;
    return 200;
  case CASE_22:
    *param_3 = 3;
    *param_4 = 2;
    *param_5 = 3;
    *param_6 = 3;
    *param_2 = &DAT_007cf398;
    return 0xaa;
  case CASE_23:
    *param_3 = 3;
    *param_4 = 1;
    *param_5 = 5;
    *param_6 = 3;
    *param_2 = &DAT_007cf3c0;
    return 0xaf;
  case CASE_24:
    *param_3 = 3;
    *param_4 = 0;
    *param_5 = 4;
    *param_6 = 3;
    *param_2 = &DAT_007cf3e8;
    return 0x8c;
  default:
    *param_3 = 7;
    *param_4 = 1;
    break;
  case CASE_26:
    *param_3 = 9;
    *param_4 = 0;
    *param_5 = 1;
    *param_6 = 1;
    *param_2 = &DAT_007cee70;
    return 0xd2;
  case CASE_27:
    *param_3 = 9;
    *param_4 = 0;
    *param_5 = 1;
    *param_6 = 2;
    *param_2 = &DAT_007cf050;
    return 0xd2;
  case CASE_28:
    *param_3 = 9;
    *param_4 = 0;
    *param_5 = 0;
    *param_6 = 3;
    *param_2 = &DAT_007cf3c0;
    return 0xd2;
  case CASE_FD:
  case CASE_FE:
    *param_3 = 7;
    *param_4 = 0;
  }
  *param_5 = 5;
  *param_6 = 2;
  *param_2 = &DAT_007cf208;
  return 0xd2;
}

// 00608B50 FUN_00608b50
#line 4 "decomp/ST.exe/functions/00608B50/decomp.c"
int __thiscall
st::fn_00608B50(void *this,uint param_1,uint *param_2,uint param_3,undefined4 param_4,
            undefined4 param_5,int param_6,undefined4 param_7,undefined4 param_8,undefined1 param_9)

{
  uint uVar1;
  int iVar2;
  int iVar3;
  uint *puVar4;
  int iVar5;
  STMessage *pSVar6;
  uint local_cc [20];
  STMessage local_7c;
  uint local_5c [5];
  uint local_48;
  int local_44;
  uint local_3c;
  uint local_38;
  int local_34;
  int local_30;
  uint local_2c;
  int local_28;
  uint local_24;
  uint local_20;
  byte local_1c;
  byte local_1b;
  int local_1a;
  uint local_14;
  uint local_10;
  int local_c;
  int local_8;

  local_14 = (uint)param_2 & 0xffff;
  local_10 = param_1 & 0xffff;
  local_c = (param_3 & 0xffff) - 0x32;
  iVar5 = 0;
  local_8 = 0;
  st::fn_006ACF0D(local_10,local_14,local_c,local_10,local_14,param_3 & 0xffff);
  iVar3 = STField<int>(this,0x1fd);
  if (iVar3 == 0) {
    iVar5 = 3;
    local_8 = 2;
  }
  else if (iVar3 == 1) {
    iVar5 = 1;
    local_8 = 0;
  }
  else if (iVar3 != 2) {
    iVar5 = 9;
    local_8 = 5;
  }
  if (iVar3 == 0) {
    uVar1 = STField<int>(this,0x1c) * 0x41c64e6d + 0x3039;
    STField<uint>(this,0x1c) = uVar1;
    iVar5 = (uVar1 >> 0x10) % (iVar5 - 1U) + iVar5;
  }
  pSVar6 = &local_7c;
  for (iVar3 = 8; iVar3 != 0; iVar3 = iVar3 + -1) {
    pSVar6->unknown_00 = 0;
    pSVar6 = reinterpret_cast<STMessage *>(&pSVar6->unknown_04);
  }
  local_7c.id = MESS_ID_CREATE;
  /* ST_CALLSITE[00608C0E]: CALL 0x00403d8c; direct=00403D8C STExplosionC::CreateGroupPart */
  iVar2 = st::fn_00403D8C(static_cast<STExplosionC *>(this),iVar5);
  if (iVar2 == iVar5) {
    if (0 < local_8) {
      puVar4 = local_cc;
      iVar3 = local_8;
      do {
        uVar1 = STField<int>(this,0x1c) * 0x41c64e6d + 0x3039;
        STField<uint>(this,0x1c) = uVar1;
        iVar3 = iVar3 + -1;
        *puVar4 = (uVar1 >> 0x10) % 3;
        puVar4 = puVar4 + 1;
      } while (iVar3 != 0);
    }
    if (local_8 < iVar2) {
      iVar3 = iVar2 - local_8;
      puVar4 = local_cc + local_8;
      do {
        uVar1 = STField<int>(this,0x1c) * 0x41c64e6d + 0x3039;
        STField<uint>(this,0x1c) = uVar1;
        iVar3 = iVar3 + -1;
        *puVar4 = (uVar1 >> 0x10) % 3 + 3;
        puVar4 = puVar4 + 1;
      } while (iVar3 != 0);
    }
    iVar3 = 0;
    if (0 < iVar2) {
      auto param_2_after_write = local_cc; /* compiler stack-slot lifetime split */
      auto param_3_after_write = (int)this + 0x219; /* compiler stack-slot lifetime split */
      do {
        memset(local_5c, 0, 0x46); /* compiler bulk-zero initialization */
        local_1c = param_9;
        local_5c[0] = 100;
        local_5c[1] = 0xff;
        local_5c[2] = 0;
        local_5c[3] = 0;
        if (0 < param_6) {
          local_44 = param_6;
        }
        local_48 = *param_2_after_write | 0x400;
        uVar1 = STField<int>(this,0x1c) * 0x41c64e6d + 0x3039;
        STField<uint>(this,0x1c) = uVar1;
        local_20 = uVar1 >> 0x10 & 3;
        local_1b = 1;
        uVar1 = STField<int>(this,0x1c) * 0x41c64e6d + 0x3039;
        local_24 = 0x9c4;
        STField<uint>(this,0x1c) = uVar1;
        local_30 = 0x78 - (uVar1 >> 0x10) % 0x3d;
        uVar1 = STField<int>(this,0x1c) * 0x41c64e6d + 0x3039;
        STField<uint>(this,0x1c) = uVar1;
        local_2c = (uVar1 >> 0x10) % 0x169;
        local_38 = local_14;
        local_34 = local_c;
        local_3c = local_10;
        uVar1 = STField<int>(this,0x1c) * 0x41c64e6d + 0x3039;
        STField<uint>(this,0x1c) = uVar1;
        local_28 = (uVar1 >> 0x10 & 3) + 9;
        local_7c.arg0.ptr = local_5c;
        local_1a = iVar3;
        /* ST_CALLSITE[00608DAB]: CALL 0x00405c9a; direct=00405C9A STParticleC::GetMessage */
        st::fn_00405C9A(*(STParticleC **)param_3_after_write,&local_7c);
        iVar3 = iVar3 + 1;
        param_2_after_write = param_2_after_write + 1;
        param_3_after_write = param_3_after_write + 4;
      } while (iVar3 < iVar2);
    }
    return iVar2;
  }
  return -1;
}

// 00608E90 FUN_00608e90
#line 4 "decomp/ST.exe/functions/00608E90/decomp.c"
/* [STMessageHandlerApplier] Recovered common GetMessage envelope/signature.
   Evidence: family_entries=forwarded:0041AF40; family_names=STGameObjC::GetMessage; ret4=11;
   direct_offsets={10:1,14:2,18:3,1c:0}; forwarded_envelope=true */

int __thiscall st::fn_00608E90(void *this,STMessage *message)

{
  STMessageId SVar1;
  uint uVar2;
  short sVar3;
  int local_EAX_15;
  int local_EAX_871;
  uint uVar3;
  uint uVar4;
  int iVar2;
  int iVar5;
  int iVar6;
  int iVar7;
  byte *puVar8;
  byte *puVar9;
  byte *local_c;
  uint local_8;

  /* ST_CALLSITE[00608E9F]: CALL 0x00403ebd; direct=00403EBD STGameObjC::GetMessage */
  local_EAX_15 = st::fn_00403EBD(static_cast<STGameObjC *>(this),message);
  if (local_EAX_15 == 0xffff) {
    return 0xffff;
  }
  SVar1 = message->id;
  if (MESS_SHARED_0003 < SVar1) {
    if (SVar1 == MESS_SHARED_010F) {
      /* ST_CALLSITE[00609615]: CALL 0x00401f6e; direct=00401F6E thunk_FUN_0060c020; [STCallResultViewApplier] presentation_only; exact direct-call result=pointer:/int; source view only; no Ghidra override */
      local_c = STPointerBoundaryCast<byte *>(st::fn_00401F6E(this,&local_8));
      if (local_c == nullptr) {
        return 0;
      }
      /* ST_CALLSITE[00609630]: CALL 0x004025f9; direct=004025F9 STPlaySystemC::SaveObjData */
      st::fn_004025F9(g_playSystem_00802A38,STField<int *>(this,0x18),local_c,local_8);
      st::fn_006AB060(&local_c);
      return 0;
    }
    if (SVar1 != MESS_ID_ALLCREATE) {
      return 0;
    }
    st::fn_004027CF(static_cast<STJellyGunC *>(this));
    return 0;
  }
  if (SVar1 == MESS_SHARED_0003) {
    if (STField<int>(this,0x1f5) == 0x4d) {
      iVar6 = STField<int>(this,0x1f9);
      iVar6 = STBiasedDiv16(iVar6, 0xc9); /* exact signed 16-bit grid-index division */
      iVar7 = STField<int>(this,0x1ed);
      iVar7 = STBiasedDiv16(iVar7, 0xc9); /* exact signed 16-bit grid-index division */
      iVar5 = STField<int>(this,0x1e9);
      iVar5 = STBiasedDiv16(iVar5, 0xc9); /* exact signed 16-bit grid-index division */
      /* ST_CALLSITE[006095C9]: CALL 0x00402554; direct=00402554 DumpClassC::sub_00496E40 */
      st::fn_00402554(g_dumpClass_007FB284,iVar5,iVar7,iVar6,STField<int>(this,0x18));
    }
    if (STField<int>(this,0x23c) != 0) {
      st::fn_00404BA6(static_cast<RecoveredRecordView_0060D220_EC588C54 *>(this));
    }
    st::fn_004012FD(static_cast<AnonShape_0060A940_933574B2 *>(this));
    return 0;
  }
  if (SVar1 == MESS_ID_NONE) {
    if ((STField<int>(this,0x221) == 0) &&
       (st::fn_004027CF(static_cast<STJellyGunC *>(this)), STField<int>(this,0x221) == 0)) {

      st::fn_00401CC1(static_cast<RecoveredRecord_006099A0_C28E2104 *>(this));
      return 0;
    }
    if (STField<int>(this,0x248) == 1) {
      if (STField<uint>(this,0x250) <= g_playSystem_00802A38->field_00E4) {

        if ((STField<int>(this,0x20d) == 5) && (iVar6 = st::fn_0040202C(static_cast<RecoveredRecordView_0060CEF0_C00F2A90 *>(this)), iVar6 == 0)) {

          st::fn_00401CC1(static_cast<RecoveredRecord_006099A0_C28E2104 *>(this));
        }
        STField<undefined1>(this,0x22f) = 0;
        STField<undefined4>(this,0x248) = 2;
      }
    }
    else if (STField<int>(this,0x248) == 2) {
      switch(STField<undefined4>(this,0x20d)) {
      case 0:
      case 1:
      case 2:
      case 3:
      case 4:
        st::fn_00401140(static_cast<RecoveredRecordView_0060AA00_20917E81 *>(this));
        if ((STField<int>(this,0x1f5) == 0x4d) && ((STField<byte>(this,0x254) & 0x1f) == 0)) {
          if (STField<int>(this,0x209) == 0) {
            st::fn_004027E8(this,0);
          }
          else {

            st::fn_00403E54(this);
          }
        }
        if ((STField<int>(this,0x1f5) == 0x4c) && ((STField<byte>(this,0x254) & 0x3f) == 0)) {

          st::fn_004038E6(this);
        }
        break;
      case 5:

        iVar6 = st::fn_00402351(static_cast<RecoveredRecordView_0060D070_8A22D3DD *>(this));
        if ((0 < iVar6) && (iVar6 == 2)) {
          st::fn_00404F57(static_cast<RecoveredRecordView_0060D220_EC588C54 *>(this));
          uVar2 = g_playSystem_00802A38->field_00E4;
          STField<undefined4>(this,0x248) = 1;
          STField<uint>(this,0x250) = uVar2 + 200;
        }
        break;
      case 6:

        iVar6 = st::fn_00402D47(static_cast<RecoveredRecordView_0060DAB0_E9F1DDF5 *>(this));
        if ((0 < iVar6) && (iVar6 == 2)) {
          st::fn_00404BA6(static_cast<RecoveredRecordView_0060D220_EC588C54 *>(this));

          st::fn_00401CC1(static_cast<RecoveredRecord_006099A0_C28E2104 *>(this));
        }
      }
      if (STField<char>(this,0x22e) != '\0') {
        if (STField<char>(this,0x225) != '\0') {

          uVar4 = st::fn_00404A02(static_cast<AnonShape_0060A4B0_7BF9A20C *>(this));
          STField<char>(this,0x225) = (char)uVar4;
          STField<int>(this,0x254) = STField<int>(this,0x254) + 1;
          return 0;
        }

        iVar2 = st::fn_0040563C(static_cast<RecoveredRecordView_0060DD70_6BD00D59 *>(this));
        STField<char>(this,0x225) = (char)iVar2;
        if ((char)iVar2 != '\0') {
          st::fn_00403580(this,0);
          STField<int>(this,0x254) = STField<int>(this,0x254) + 1;
          return 0;
        }
      }
    }
    STField<int>(this,0x254) = STField<int>(this,0x254) + 1;
    return 0;
  }
  if (SVar1 != MESS_ID_CREATE) {
    return 0;
  }
  puVar8 = reinterpret_cast<byte *>(((message->arg0).ptr));
  puVar9 = (byte *)((int)this + 0x1d5);
  memmove(puVar9, puVar8, 0x50); /* compiler REP MOVS byte copy */
  if (STField<int>(this,0x1e1) == 2) {

    st::fn_00402A04(static_cast<STFieldC *>(this),static_cast<RecoveredRecord_0060C1A0_C56C5993 *>((message->arg0).ptr));
    return 0;
  }
  iVar6 = STField<int>(this,0x1f9) / 0xc9;
  STField<int>(this,0x24c) = iVar6;
  switch(STField<undefined4>(this,0x1f5)) {
  case 0x3d:
    STField<undefined4>(this,0x20d) = 3;
    STField<undefined4>(this,0x219) = 0x19;
    STField<undefined4>(this,0x211) = 0;
    STField<undefined4>(this,0x215) = 1;
    STField<undefined1>(this,0x225) = 0;
    break;
  case 0x41:
    STField<undefined4>(this,0x20d) = 3;
    STField<undefined4>(this,0x219) = 0x19;
    STField<undefined4>(this,0x211) = 0;
    STField<undefined4>(this,0x215) = 1;
    STField<undefined1>(this,0x225) = 0;
    STField<undefined1>(this,0x22e) = 0;
    break;
  case 0x42:
    STField<undefined4>(this,0x20d) = 0;
    STField<undefined4>(this,0x219) = 0x19;
    STField<undefined4>(this,0x211) = 2;
    STField<undefined4>(this,0x215) = 1;
    goto LAB_006091f5;
  case 0x43:
    STField<undefined4>(this,0x20d) = 0;
    STField<undefined4>(this,0x211) = 1;
    STField<undefined4>(this,0x215) = 1;
    STField<undefined4>(this,0x219) = 0x19;
    STField<int>(this,0x1e9) = STField<int>(this,0x1e9) + 100;
    STField<int>(this,0x1ed) = STField<int>(this,0x1ed) + 100;
    goto LAB_006091f5;
  case 0x4c:
    STField<undefined4>(this,0x20d) = 3;
    STField<undefined4>(this,0x219) = 0x4b;
    STField<undefined4>(this,0x211) = 0;
    STField<undefined4>(this,0x215) = 1;
    STField<undefined1>(this,0x225) = 0;
    goto LAB_00609202;
  case 0x4d:
    STField<undefined4>(this,0x20d) = 3;
    STField<undefined4>(this,0x21d) = 2;
    STField<undefined4>(this,0x219) = 0x6e;
    STField<undefined4>(this,0x211) = 7;
    STField<undefined4>(this,0x215) = 6;
    STField<undefined1>(this,0x22e) = 1;
    STField<undefined1>(this,0x225) = 0;
    if (STField<int>(this,0x209) == 0) {
LAB_00609164:

      st::fn_00401CC1(static_cast<RecoveredRecord_006099A0_C28E2104 *>(this));
    }
    else {
      iVar6 = (short)iVar6;
      if (STField<int>(this,0x1f9) < 0) {
        iVar6 = iVar6 + -1;
      }
      iVar7 = STField<int>(this,0x1ed);
      iVar7 = STBiasedDiv16(iVar7, 0xc9); /* exact signed 16-bit grid-index division */
      iVar5 = STField<int>(this,0x1e9);
      iVar5 = STBiasedDiv16(iVar5, 0xc9); /* exact signed 16-bit grid-index division */
      st::fn_00402CE8(iVar5,iVar7,STField<uint *>(this,0x1d9),iVar6,STField<uint>(this,0x18)
                         ,this);
      if (STField<int>(this,0x209) != 0) {
        if ((STField<int>(this,0x221) == 0) &&
           (st::fn_004027CF(static_cast<STJellyGunC *>(this)), STField<int>(this,0x221) == 0)) goto LAB_00609164;

        st::fn_00403E54(this);
      }
    }
    break;
  case 0x58:
    STField<undefined4>(this,0x20d) = 6;
    STField<undefined4>(this,0x219) = 100;
    STField<undefined4>(this,0x211) = 4;
    STField<undefined4>(this,0x215) = 0;
    goto LAB_006091f5;
  case 0x65:
    STField<undefined4>(this,0x20d) = 5;
    STField<undefined4>(this,0x219) = 1;
    STField<undefined4>(this,0x211) = 2;
    STField<undefined4>(this,0x215) = 1;
LAB_006091f5:

    local_EAX_871 = st::fn_0040563C(static_cast<RecoveredRecordView_0060DD70_6BD00D59 *>(this));
    STField<char>(this,0x225) = (char)local_EAX_871;
LAB_00609202:
    STField<undefined1>(this,0x22e) = 1;
    break;
  case 0x73:
    STField<undefined4>(this,0x20d) = 3;
    STField<int>(this,0x1e9) = STField<int>(this,0x1e9) + 100;
    STField<int>(this,0x1ed) = STField<int>(this,0x1ed) + 100;
    STField<undefined4>(this,0x219) = 0x24;
    STField<undefined4>(this,0x211) = 4;
    STField<undefined4>(this,0x215) = 1;
    STField<undefined1>(this,0x225) = 0;
    goto LAB_00609202;
  }
  switch(STField<undefined4>(this,0x20d)) {
  case 2:
    STField<int>(this,0x219) = STField<int>(this,0x219) << 1;
    break;
  case 4:
    iVar6 = STField<int>(this,0x219);
    if (iVar6 != 0) {
      STField<float>(this,0x22a) =
           (float)((STField<int>(this,0x1f9) - STField<int>(this,0x1fd)) / iVar6);
    }
    STField<undefined1>(this,0x22e) = 1;
    STField<int>(this,0x219) = iVar6 * 2;
    break;
  case 5:

    iVar6 = st::fn_0040576D(this,6);
    if (iVar6 != 0) {

      iVar6 = st::fn_0040202C(static_cast<RecoveredRecordView_0060CEF0_C00F2A90 *>(this));
joined_r0x0060929e:
      if (iVar6 != 0) break;
    }
    goto LAB_006092a0;
  case 6:

    iVar6 = st::fn_0040576D(this,5);
    if (iVar6 != 0) {
      iVar6 = st::fn_00402135(this,5,0x14);
      goto joined_r0x0060929e;
    }
LAB_006092a0:

    st::fn_00401CC1(static_cast<RecoveredRecord_006099A0_C28E2104 *>(this));
  }
  /* ST_CALLSITE[006092B0]: CALL 0x004017b7; direct=004017B7 STFieldC::CreateField */
  uVar3 = st::fn_004017B7(static_cast<STFieldC *>(this),STField<uint>(this,0x219));
  if ((int)uVar3 < 1) {
    return 0xffff;
  }
  switch(STField<undefined4>(this,0x20d)) {
  case 0:
  case 1:
  case 2:
  case 3:
  case 4:

    st::fn_004039DB(static_cast<RecoveredRecordView_0060A000_E5492323 *>(this));
    if (STField<int>(this,0x1f5) == 0x4d) {
      STField<undefined4>(this,0x248) = 2;
      goto switchD_006092d2_default;
    }
    break;
  case 5:

    st::fn_004039DB(static_cast<RecoveredRecordView_0060A000_E5492323 *>(this));
    STField<undefined4>(this,0x248) = 2;
    goto switchD_006092d2_default;
  case 6:

    iVar6 = st::fn_0040179E(static_cast<RecoveredRecordView_0060D940_344D28E6 *>(this));
    if (iVar6 == 0) {

      st::fn_00401CC1(static_cast<RecoveredRecord_006099A0_C28E2104 *>(this));
      goto switchD_006092d2_default;
    }
    break;
  default:
    goto switchD_006092d2_default;
  }
  STField<undefined4>(this,0x248) = 1;
switchD_006092d2_default:
  if (STField<char>(this,0x225) == '\0') {
    return 0;
  }
  /* ST_CALLSITE[00609336]: CALL 0x004010f5; direct=004010F5 STFieldC::sub_00609CD0 */
  st::fn_004010F5(static_cast<STFieldC *>(this));
  return 0;
}

// 00609920 FUN_00609920
#line 4 "decomp/ST.exe/functions/00609920/decomp.c"
/* [STUnclaimedCodeApplier] Exact function entry recovered from thunk_target.
   Evidence: P:007CA93C>00401172

   [STObjectFactoryApplier] Central object factory for 0x0134 (ST_OBJECT_TYPE_0134).
   Evidence: registry[67] at 007CA938 stores type 0x0134 and executable pointer 00401172; allocation
   size 600 has no unique current class-layout match */

void * __cdecl st::fn_00609920(void)

{
  STGroupBoatC *pSVar1;
  uint *puVar2;
  /* ST_CALLSITE[00609925]: CALL 0x006b04d0; direct=006B04D0 FUN_006b04d0; [STCallResultViewApplier] readability_validated; exact direct-call result=pointer:/STGroupBoatC; signature=__stdcall;pointer:/STGroupBoatC;/uint */
  pSVar1 = st::pointer_boundary_cast<STGroupBoatC *>(st::fn_006B04D0(600));
  if (pSVar1 != nullptr) {

    puVar2 = st::fn_00401ABE(pSVar1);
    return puVar2;
  }
  return nullptr;
}

// 00609950 FUN_00609950
#line 4 "decomp/ST.exe/functions/00609950/decomp.c"
undefined4 * __fastcall st::fn_00609950(STGroupBoatC *param_1)

{
  uint *puVar2;
  /* ST_CALLSITE[00609954]: CALL 0x00401933; direct=00401933 STGameObjC::STGameObjC */
  st::fn_00401933(reinterpret_cast<STGameObjC *>(param_1));
  param_1->vtable = reinterpret_cast<STGroupBoatCVTable *>(&st_global_0079CC28);
  if (param_1 == nullptr) {
    puVar2 = nullptr;
  }
  else {
    puVar2 = (undefined4 *)((int)&param_1->field_01D2 + 3);
  }
  memset(puVar2, 0, 0x83); /* compiler bulk-zero initialization */
  puVar2 = reinterpret_cast<uint *>(((byte *)puVar2 + 0x80));
  param_1->field_0x225 = 1;
  return (undefined4 *)&param_1->vtable;
}

// 006099A0 FUN_006099a0
#line 4 "decomp/ST.exe/functions/006099A0/decomp.c"
/* [STPrototypeApplier] Propagated return.
   Evidence: 006099A0 returns return of sub_006E60A0 @ 006099C6 */

int __fastcall st::fn_006099A0(RecoveredRecord_006099A0_C28E2104 *param_1)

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

// 0060A000 FUN_0060a000
#line 4 "decomp/ST.exe/functions/0060A000/decomp.c"
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4 __fastcall st::fn_0060A000(RecoveredRecordView_0060A000_E5492323 *param_1)

{
  int iVar1;
  uint uVar2;
  uint uVar3;
  int iVar4;
  uint *puVar5;
  float10 fVar6;
  /* ST_PSEUDO[return_width_artifact]: candidate call-output artifact: verify return width, clobbers, or x87 state */
  unkbyte10 extraout_ST0;
  /* ST_PSEUDO[return_width_artifact]: candidate call-output artifact: verify return width, clobbers, or x87 state */
  float10 extraout_ST0_00;
  /* ST_PSEUDO[return_width_artifact]: candidate call-output artifact: verify return width, clobbers, or x87 state */
  unkbyte10 extraout_ST0_01;
  /* ST_PSEUDO[return_width_artifact]: candidate call-output artifact: verify return width, clobbers, or x87 state */
  float10 extraout_ST0_02;
  longlong lVar7;
  int local_18;
  int local_14;
  int local_10;
  uint local_c;
  int local_8;

  local_18 = 0;
  if (param_1->field_0234 != 0) {
    local_14 = 0;
    /* ST_PSEUDO[raw_pointer_offset]: candidate structure field after proof; otherwise retain buffer arithmetic */
    local_8 = *(int *)(param_1->field_0234 + 0xc);
    switch(param_1->field_020D) {
    case 0:
    case 3:
      if (param_1->field_01F5 == 0x4d) {
        local_8 = local_8 / param_1->field_021D;
        local_18 = (int)(0x3ed / (longlong)param_1->field_021D);
      }
      fVar6 = (float10)_DAT_0079c5a4 / (float10)local_8;
      if (param_1->field_020D == 3) {
        param_1->field_01FD = param_1->field_01F9;
      }
      break;
    default:
      fVar6 = (float10)_DAT_0079c5a4 / (float10)local_8;
      break;
    case 2:
    case 4:
      fVar6 = (float10)_DAT_0079cd28 / (float10)local_8;
      local_14 = local_8 / 2;
    }
    local_10 = 0;
    param_1->field_0226 = param_1->field_01FD;
    param_1->field_0230 = 1;
    local_c = 0;
    if (0 < local_8) {
      do {
        if (param_1->field_01F5 == 0x4d) {
          iVar4 = 0;
          if (0 < param_1->field_021D) {
            do {
              uVar3 = iVar4 * local_8 + local_c;
              iVar1 = param_1->field_0234;
              if ((uVar3 < STField<uint>(iVar1,0xC)) &&
                 (puVar5 = (undefined4 *)(STField<int>(iVar1,0x8) * uVar3 + STField<int>(iVar1,0x1C)),
                 puVar5 != nullptr)) {
                puVar5[0xb] = (float)((float10)(int)local_c * fVar6);
                fcos((float10)(int)local_c * fVar6);
                lVar7 = st::fn_0072E288();
                /* ST_PSEUDO[return_width_artifact]: candidate call-output artifact: verify return width, clobbers, or x87 state */
                fsin(extraout_ST0);
                puVar5[3] = (int)lVar7 + param_1->field_01E9;
                lVar7 = st::fn_0072E288();
                puVar5[4] = (int)lVar7 + param_1->field_01ED;
                puVar5[5] = iVar4 * local_18 + param_1->field_01F1;
                puVar5[6] = param_1->field_01E9;
                puVar5[7] = param_1->field_01ED;
                puVar5[8] = param_1->field_01F1;
                puVar5[1] = 0xffffffff;
                /* ST_PSEUDO[return_width_artifact]: candidate call-output artifact: verify return width, clobbers, or x87 state */
                fVar6 = extraout_ST0_00;
                if (iVar4 == 0) {
                  uVar2 = param_1->field_0215;
                  puVar5[9] = local_10;
                  *puVar5 = uVar2;
                  puVar5[10] = 7;
                  if ((int)local_c % 3 == 0) {
                    puVar5[1] = 0;
                  }
                }
                else {
                  uVar2 = param_1->field_0211;
                  puVar5[10] = 0;
                  *puVar5 = uVar2;
                  iVar1 = param_1->field_01FD;
                  uVar3 = param_1->field_001C * 0x41c64e6d + 0x3039;
                  param_1->field_001C = uVar3;
                  puVar5[9] = 0;
                  puVar5[0xd] = 0;
                  puVar5[0xc] = (float)((uVar3 >> 0x10) % (iVar1 - 99U) + 200);
                }
              }
              local_10 = local_10 + 1;
              if (6 < local_10) {
                local_10 = 0;
              }
              iVar4 = iVar4 + 1;
            } while (iVar4 < param_1->field_021D);
          }
        }
        else {
          iVar4 = param_1->field_0234;
          if ((local_c < STField<uint>(iVar4,0xC)) &&
             (puVar5 = (undefined4 *)(STField<int>(iVar4,0x8) * local_c + STField<int>(iVar4,0x1C)),
             puVar5 != nullptr)) {
            puVar5[0xb] = (float)((float10)(int)local_c * fVar6);
            fcos((float10)(int)local_c * fVar6);
            lVar7 = st::fn_0072E288();
            /* ST_PSEUDO[return_width_artifact]: candidate call-output artifact: verify return width, clobbers, or x87 state */
            fsin(extraout_ST0_01);
            puVar5[3] = (int)lVar7 + param_1->field_01E9;
            lVar7 = st::fn_0072E288();
            puVar5[4] = (int)lVar7 + param_1->field_01ED;
            puVar5[5] = param_1->field_01F1;
            iVar4 = param_1->field_01E9;
            puVar5[6] = iVar4;
            puVar5[7] = param_1->field_01ED;
            if (param_1->field_01F5 == 0x4d) {
              puVar5[6] = iVar4 + 100;
              puVar5[7] = puVar5[7] + 100;
            }
            puVar5[8] = param_1->field_01F1;
            if ((param_1->field_020D == 4) && ((int)local_c <= local_14)) {
              puVar5[0xc] = (float)(int)local_c * param_1->field_022A;
            }
            if ((local_14 < 1) || ((int)local_c <= local_14)) {
              *puVar5 = param_1->field_0211;
            }
            else {
              *puVar5 = param_1->field_0215;
            }
            puVar5[10] = 0;
            puVar5[9] = local_10;
            local_10 = local_10 + 1;
            /* ST_PSEUDO[return_width_artifact]: candidate call-output artifact: verify return width, clobbers, or x87 state */
            fVar6 = extraout_ST0_02;
            if (-1 < local_10) {
              local_10 = 0;
            }
          }
        }
        local_c = local_c + 1;
      } while ((int)local_c < local_8);
    }
    param_1->field_0254 = 0;
    return 0;
  }
  return 0;
}

// 0060A430 FUN_0060a430
#line 4 "decomp/ST.exe/functions/0060A430/decomp.c"
/* [STReturnSemanticsApplier] ignored_eax_void.
   Evidence: all observed direct callers ignore the return register (ignored=2, used=0, unknown=0),
   and decompilation contains no value return */

void __thiscall st::fn_0060A430(void *this,int param_1)

{
  uint uVar1;
  /* ST_CALLSITE[0060A43A]: CALL 0x00405c1d; direct=00405C1D STFieldC::InitSprSistem */
  st::fn_00405C1D(static_cast<STFieldC *>(this),param_1);
  uVar1 = st::fn_00404A02(static_cast<AnonShape_0060A4B0_7BF9A20C *>(this));
  STField<char>(this,0x225) = (char)uVar1;
  STField<undefined1>(this,0x22e) = 1;
  return;
}

// 0060A470 FUN_0060a470
#line 4 "decomp/ST.exe/functions/0060A470/decomp.c"
void __fastcall st::fn_0060A470(RecoveredRecordView_0060A470_1D73D583 *param_1)

{
  if (param_1->field_01F5 == 0x4d) {

    st::fn_00403C8D(param_1,1);
    return;
  }
  st::fn_004033EB(reinterpret_cast<AnonShape_0060A940_933574B2 *>(param_1));
  param_1->field_0225 = 0;
  param_1->field_022E = 0;
  return;
}

// 0060A4B0 FUN_0060a4b0
#line 4 "decomp/ST.exe/functions/0060A4B0/decomp.c"
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4 __fastcall st::fn_0060A4B0(AnonShape_0060A4B0_7BF9A20C *param_1)

{
  int iVar1;
  AnonNested_0060A4B0_0234_BD227FFA *pAVar2;
  short sVar3;
  VisibleClassTy *pVVar4;
  int iVar5;
  int iVar6;
  int iVar7;
  int local_20;
  int local_1c;
  uint local_18;
  uint local_14;
  AnonShape_0060A4B0_7BF9A20C *local_10;
  int local_c;
  int local_8;

  local_18 = 0;
  if (param_1->field_0234 != nullptr) {
    iVar1 = param_1->field_0234->field_000C;
    local_14 = 0;
    local_10 = param_1;
    if (0 < iVar1) {
      do {
        pVVar4 = g_visibleClass_00802A88;
        pAVar2 = param_1->field_0234;
        if ((((local_14 < (uint)pAVar2->field_000C) &&
             (iVar7 = pAVar2->field_0008 * local_14 + pAVar2->field_001C, iVar7 != 0)) &&
            (-1 < STField<int>(iVar7,0x3C))) && (STField<int>(iVar7,0x4) != -1)) {
          local_c = 1;
          if (g_visibleClass_00802A88 != nullptr) {
            iVar6 = STField<int>(iVar7,0x14);
            local_8 = STBiasedDiv16(iVar6, 200); /* exact signed 16-bit grid-index division */
            iVar6 = STField<int>(iVar7,0x10);
            iVar6 = STBiasedDiv16(iVar6, 0xc9); /* exact signed 16-bit grid-index division */
            iVar5 = STField<int>(iVar7,0xC);
            iVar5 = STBiasedDiv16(iVar5, 0xc9); /* exact signed 16-bit grid-index division */
            if ((((DAT_0080874d == -1) || (g_visibleClass_00802A88->field_00F8 == 0)) ||
                /* ST_CALLSITE[0060A5DB]: CALL 0x00403f53; direct=00403F53 VisibleClassTy::sub_00558C00 */
                ((st::fn_00403F53
                            (g_visibleClass_00802A88,g_visibleClass_00802A88->field_010C,iVar5,iVar6
                             ,&local_1c,&local_20), local_8 < 0 || ((4 < local_8 || (local_1c < 0)))
                 ))) || ((pVVar4->field_0030 <= local_1c ||
                         ((((iVar6 = g_centeredOffsets5[local_8] + local_20, iVar6 < 0 ||
                            (pVVar4->field_0034 <= iVar6)) || (pVVar4->field_004C == nullptr))
                          || (pVVar4->field_004C[local_1c + iVar6 * pVVar4->field_0030] != 0)))))) {
              if (STField<int>(iVar7,0x4) == 0) {
                st::fn_006EAAA0
                          (g_sT3DSMAPContext_00807598,STField<uint>(iVar7,0x3C),0);
                STField<undefined4>(iVar7,0x4) = 1;
              }
            }
            else if (STField<int>(iVar7,0x4) == 1) {
              st::fn_006EAB60(g_sT3DSMAPContext_00807598,STField<uint>(iVar7,0x3C));
              STField<undefined4>(iVar7,0x4) = 0;
              local_c = 0;
            }
          }
          param_1 = local_10;
          if (STField<int>(iVar7,0x28) != 0) {
            if (STField<int>(iVar7,0x24) < STField<int>(iVar7,0x28)) {
              STField<int>(iVar7,0x24) = STField<int>(iVar7,0x24) + 1;
            }
            else {
              STField<undefined4>(iVar7,0x24) = 0;
            }
          }
          if (local_c != 0) {
            if (*(int *)&local_10[1].field_0x10 == 1) {
              if (STField<int>(iVar7,0x4) != 0) {
                st::fn_006EAB60
                          (g_sT3DSMAPContext_00807598,STField<uint>(iVar7,0x3C));
                STField<undefined4>(iVar7,0x4) = 0;
              }
            }
            else {
              st::fn_006EA270
                        (g_sT3DSMAPContext_00807598,STField<uint>(iVar7,0x3C),0,
                         STField<uint>(iVar7,0x24));
              st::fn_006EA960
                        (g_sT3DSMAPContext_00807598,STField<uint>(iVar7,0x3C),
                         (float)STField<int>(iVar7,0xC) * _DAT_007904f8 * _DAT_007904f0,
                         (float)STField<int>(iVar7,0x10) * _DAT_007904f8 * _DAT_007904f0,
                         (float)STField<int>(iVar7,0x14) * _DAT_007904f8 * _DAT_007904f0 +
                         _DAT_007904fc);
              local_18 = 1;
            }
          }
        }
        local_14 = local_14 + 1;
      } while ((int)local_14 < iVar1);
    }
    return local_18;
  }
  return 0;
}

// 0060A800 FUN_0060a800
#line 4 "decomp/ST.exe/functions/0060A800/decomp.c"
int __thiscall st::fn_0060A800(void *this,int param_1)

{
  int iVar1;
  uint uVar2;
  int iVar3;
  int iVar4;
  uint uVar5;

  iVar3 = STField<int>(this,0x234);
  if (iVar3 != 0) {
    iVar1 = STField<int>(iVar3,0xC);
    uVar5 = 0;
    if (0 < iVar1) {
      do {
        iVar3 = STField<int>(this,0x234);
        if (((uVar5 < STField<uint>(iVar3,0xC)) &&
            (iVar4 = STField<int>(iVar3,0x8) * uVar5 + STField<int>(iVar3,0x1C), iVar4 != 0)) &&
           (uVar2 = STField<uint>(iVar4,0x3C), -1 < (int)uVar2)) {
          if (param_1 == 0) {
            iVar3 = st::fn_006EAAA0(g_sT3DSMAPContext_00807598,uVar2,0);
            STField<undefined4>(iVar4,0x4) = 1;
          }
          else if ((int)uVar5 < iVar1 / STField<int>(this,0x21d)) {
            iVar3 = (int)uVar5 / 3;
            if ((int)uVar5 % 3 != 0) {
              st::fn_006EAB60(g_sT3DSMAPContext_00807598,uVar2);
              STField<undefined4>(iVar4,0x4) = 0xffffffff;
              iVar3 = st::fn_006E8BA0
                                (g_sT3DSMAPContext_00807598,STField<uint>(iVar4,0x3C));
              STField<undefined4>(iVar4,0x3C) = 0xffffffff;
            }
          }
          else {
            st::fn_006EAB60(g_sT3DSMAPContext_00807598,uVar2);
            STField<undefined4>(iVar4,0x4) = 0xffffffff;
            iVar3 = st::fn_006E8BA0
                              (g_sT3DSMAPContext_00807598,STField<uint>(iVar4,0x3C));
            STField<undefined4>(iVar4,0x3C) = 0xffffffff;
          }
        }
        uVar5 = uVar5 + 1;
      } while ((int)uVar5 < iVar1);
    }
  }
  return iVar3;
}

// 0060A940 FUN_0060a940
#line 4 "decomp/ST.exe/functions/0060A940/decomp.c"
void __fastcall st::fn_0060A940(AnonShape_0060A940_933574B2 *param_1)

{
  AnonNested_0060A940_0234_EAD23A7B *pAVar1;
  int iVar2;
  int iVar3;
  uint uVar4;

  iVar2 = 0;
  if (param_1->field_0234 != nullptr) {
    iVar2 = param_1->field_0234->field_000C;
  }
  uVar4 = 0;
  if (0 < iVar2) {
    do {
      pAVar1 = param_1->field_0234;
      if (((uVar4 < (uint)pAVar1->field_000C) &&
          (iVar3 = pAVar1->field_0008 * uVar4 + pAVar1->field_001C, iVar3 != 0)) &&
         (-1 < (int)STField<uint>(iVar3,0x3C))) {
        st::fn_006E8BA0(g_sT3DSMAPContext_00807598,STField<uint>(iVar3,0x3C));
        STField<undefined4>(iVar3,0x3C) = 0xffffffff;
      }
      uVar4 = uVar4 + 1;
    } while ((int)uVar4 < iVar2);
  }
  return;
}

// 0060A9D0 FUN_0060a9d0
#line 4 "decomp/ST.exe/functions/0060A9D0/decomp.c"
void __fastcall st::fn_0060A9D0(AnonShape_0060A940_933574B2 *param_1)

{
  st::fn_004033EB(param_1);
  st::fn_006AE110(reinterpret_cast<DArrayTy *>(param_1->field_0234));
  param_1->field_0234 = nullptr;
  return;
}

// 0060AA00 FUN_0060aa00
#line 4 "decomp/ST.exe/functions/0060AA00/decomp.c"
void __fastcall st::fn_0060AA00(RecoveredRecordView_0060AA00_20917E81 *param_1)

{
  int iVar1;
  float fVar2;
  uint uVar3;
  int iVar4;
  uint uVar5;
  int iVar6;
  float10 fVar7;
  /* ST_PSEUDO[return_width_artifact]: candidate call-output artifact: verify return width, clobbers, or x87 state */
  float10 extraout_ST0;
  /* ST_PSEUDO[return_width_artifact]: candidate call-output artifact: verify return width, clobbers, or x87 state */
  float10 extraout_ST0_00;
  /* ST_PSEUDO[call_clobber_piece]: candidate volatile-register merge after CALL: split the partial-register lifetime */
  unkbyte10 extraout_ST1;
  longlong lVar8;
  uint local_1c;
  int local_18;
  int local_14;
  int local_10;
  float local_8;

  local_8 = 0.0;
  local_14 = 0;
  /* ST_PSEUDO[raw_pointer_offset]: candidate structure field after proof; otherwise retain buffer arithmetic */
  local_10 = *(int *)(param_1->field_0234 + 0xc);
  switch(param_1->field_020D) {
  case 1:
  case 3:
    if (param_1->field_01F5 == 0x4d) {
      local_8 = 0.0072;
      local_10 = local_10 / param_1->field_021D;
    }
    else if (param_1->field_01F5 == 0x4c) {
      local_8 = 0.009;
    }
    else {
      local_8 = 0.36;
    }
    break;
  case 2:
  case 4:
    local_8 = 0.36;
    local_14 = local_10 / 2;
  }
  local_1c = 0;
  if (0 < local_10) {
    do {
      if (param_1->field_01F5 == 0x4d) {
        local_18 = 0;
        if (0 < param_1->field_021D) {
          do {
            iVar6 = param_1->field_0234;
            uVar3 = local_18 * local_10 + local_1c;
            if ((uVar3 < STField<uint>(iVar6,0xC)) &&
               (iVar6 = STField<int>(iVar6,0x8) * uVar3 + STField<int>(iVar6,0x1C), iVar6 != 0)) {
              fVar7 = (float10)STField<float>(iVar6,0x2C) - (float10)local_8;
              STField<float>(iVar6,0x2C) = (float)fVar7;
              if (local_18 != 0) {
                uVar3 = STField<int>(iVar6,0x34) + 1;
                STField<uint>(iVar6,0x34) = uVar3;
                STField<float>(iVar6,0x30) = (float)((uVar3 >> 1) + 10) + STField<float>(iVar6,0x30);
                lVar8 = st::fn_0072E288();
                STField<int>(iVar6,0x24) = (int)lVar8;
                /* ST_PSEUDO[return_width_artifact]: candidate call-output artifact: verify return width, clobbers, or x87 state */
                if ((float10)(param_1->field_01FD + 100) <= extraout_ST0) {
                  STField<undefined4>(iVar6,0x30) = 0x43480000;
                  STField<undefined4>(iVar6,0x34) = 0;
                }
                st::fn_0072E288();
                /* ST_PSEUDO[return_width_artifact]: candidate call-output artifact: verify return width, clobbers, or x87 state */
                fVar7 = extraout_ST0_00;
              }
              fcos(fVar7);
              lVar8 = st::fn_0072E288();
              /* ST_PSEUDO[call_clobber_piece]: candidate volatile-register merge after CALL: split the partial-register lifetime */
              fsin(extraout_ST1);
              iVar1 = (int)lVar8 + STField<int>(iVar6,0x18);
              STField<int>(iVar6,0xC) = iVar1;
              lVar8 = st::fn_0072E288();
              iVar4 = (int)lVar8 + STField<int>(iVar6,0x1C);
              STField<int>(iVar6,0x10) = iVar4;
              st::fn_006E3210
                        (g_sT3DSMAPContext_00807598,
                         (iVar1 * g_sT3DSMAPContext_00807598->field_0380) / 0xc9,
                         (iVar4 * g_sT3DSMAPContext_00807598->field_0380) / 0xc9);
              lVar8 = st::fn_0072E288();
              STField<int>(iVar6,0x14) = (short)lVar8 + 0x2d;
            }
            local_18 = local_18 + 1;
          } while (local_18 < param_1->field_021D);
        }
      }
      else {
        iVar6 = param_1->field_0234;
        if ((local_1c < STField<uint>(iVar6,0xC)) &&
           (iVar6 = STField<int>(iVar6,0x8) * local_1c + STField<int>(iVar6,0x1C), iVar6 != 0)) {
          if (param_1->field_020D == 3) {
            STField<float>(iVar6,0x2C) = STField<float>(iVar6,0x2C) - local_8;
          }
          else if ((param_1->field_020D == 4) && ((int)local_1c <= local_14)) {
            STField<float>(iVar6,0x2C) = STField<float>(iVar6,0x2C) - local_8;
            st::fn_0072E288();
            fVar2 = param_1->field_022A + STField<float>(iVar6,0x30);
            STField<float>(iVar6,0x30) = fVar2;
            if ((float)param_1->field_01F9 <= fVar2) {
              STField<float>(iVar6,0x30) = (float)(int)param_1->field_01FD;
            }
          }
          else {
            STField<float>(iVar6,0x2C) = local_8 + STField<float>(iVar6,0x2C);
          }
          fcos((float10)STField<float>(iVar6,0x2C));
          lVar8 = st::fn_0072E288();
          fsin((float10)STField<float>(iVar6,0x2C));
          STField<int>(iVar6,0xC) = (int)lVar8 + STField<int>(iVar6,0x18);
          lVar8 = st::fn_0072E288();
          STField<int>(iVar6,0x10) = (int)lVar8 + STField<int>(iVar6,0x1C);
        }
      }
      local_1c = local_1c + 1;
    } while ((int)local_1c < local_10);
  }
  if ((param_1->field_020D != 4) && (param_1->field_020D != 3)) {
    param_1->field_022A = (float)(param_1->field_0230 * 0x1e);
    lVar8 = st::fn_0072E288();
    iVar6 = (int)lVar8;
    param_1->field_0226 = iVar6;
    if (iVar6 < param_1->field_01F9) {
      if (iVar6 <= (int)param_1->field_01FD) {
        param_1->field_0230 = 1;
      }
    }
    else {
      param_1->field_0226 = param_1->field_01FD;
      uVar3 = g_playSystem_00802A38->field_00E4;
      param_1->field_0248 = 1;
      param_1->field_0250 = uVar3 + 0x1e;
    }
  }
  uVar3 = param_1->field_0226 - param_1->field_01F9 / 2;
  uVar5 = (int)uVar3 >> 0x1f;
  if ((((float)(int)((uVar3 ^ uVar5) - uVar5) < param_1->field_022A) &&
      (param_1->field_022F == '\0')) &&
     ((param_1->field_01F5 == 0x43 || (param_1->field_01F5 == 0x42)))) {

    st::fn_004038E6(param_1);
    param_1->field_022F = 1;
  }
  return;
}

// 0060AEF0 FUN_0060aef0
#line 4 "decomp/ST.exe/functions/0060AEF0/decomp.c"
/* WARNING: Function: __alloca_probe replaced with injection: alloca_probe */
/* WARNING: Unable to track spacebase fully for stack */

int __fastcall st::fn_0060AEF0(void *param_1)

{
  alignas(4) byte st_stack_frame[272];

  uint32_t _local_b4;
  uint32_t _local_b8;
  uint32_t _local_c4;
  uint32_t _local_c8;

  AnonShape_0060AEF0_F338F36E *pAVar1;
  uint *puVar2;
  AnonShape_0060AEF0_F338F36E *pAVar3;
  byte bVar4;
  byte bVar5;
  byte bVar6;
  icall_0041F330_FUN_0041f330_for_STFishC *piVar7;
  vfunc_00405321_FUN_0057dfb0 *pvVar8;
  icall_0041F370_FUN_0041f370_for_STFishC *piVar9;
  icall_0041C2C0_FUN_0041c2c0_for_STFishC *piVar10;
  void *this;
  VisibleClassTy *pVVar11;
  byte *puVar12;
  byte *puVar13;
  short sVar14;
  int iVar15;
  int iVar16;
  dword dVar17;
  uint uVar18;
  int local_EAX_1165;
  int iVar12;
  int uVar15;
  int iVar19;
  int local_EAX_2543;
  uint uVar19;
  int local_EAX_2593;
  short sVar20;
  short sVar21;
  int iVar22;
  int iVar23;
  byte *puVar24;
  byte *puVar25;
  STFishC *pSVar26;
  bool bVar27;
  int local_d8;
  int local_d4 [3];
  byte local_c8;
  undefined3 uStack_c7;
  byte local_c4;
  undefined3 uStack_c3;
  byte local_b8;
  undefined3 uStack_b7;
  byte local_b4;
  undefined3 uStack_b3;
  byte *local_ac;
  byte *local_a8;
  int local_a4;
  short local_a0 [2];
  short local_9c [2];
  int local_98;
  short local_94 [4];
  int local_8c;
  int local_88;
  int local_84;
  int local_80;
  int local_7c;
  int local_78;
  AnonShape_0060AEF0_F338F36E *local_74;
  short local_70 [2];
  int local_6c;
  int local_68;
  short local_60 [4];
  uint local_58;
  short local_50 [2];
  int local_4c;
  int local_48;
  int local_40;
  int local_3c;
  short local_34 [6];
  short local_28 [2];
  int local_24;
  short local_20 [2];
  byte *local_1c;
  void *local_14;
  byte *puStack_10;
  undefined *puStack_c;
  uint local_8;
  local_8 = 0xffffffff;
  puStack_c = (undefined *)&DAT_0079cd38;
  puStack_10 = (byte *)&st_image_0072D964;
  local_14 = ExceptionList;
  local_1c = (st_stack_frame + 4);
  local_88 = 0;
  local_4c = 0;
  local_74 = nullptr;
  local_ac = nullptr;
  ExceptionList = &local_14;
  if (STField<int>(param_1,0x1f5) == 0x42) {
    ExceptionList = &local_14;

    iVar15 = st::fn_0040186B(STField<int>(param_1,0x1d9),0x1c);
    if (iVar15 == 0) {
      iVar15 = DAT_007950ec / 0xc9;
    }
    else {
      iVar15 = DAT_007950ec / 0xc9 + 2;
    }
    STField<int>(param_1,0x24c) = iVar15;
  }
  iVar15 = STField<int>(param_1,0x1e9);
  local_7c = STBiasedDiv16(iVar15, 0xc9); /* exact signed 16-bit grid-index division */
  iVar15 = STField<int>(param_1,0x1ed);
  local_8c = STBiasedDiv16(iVar15, 0xc9); /* exact signed 16-bit grid-index division */
  iVar15 = STField<int>(param_1,0x24c);
  iVar23 = local_8c - iVar15;
  if (iVar23 < 0) {
    iVar23 = 0;
  }
  local_24 = local_7c - iVar15;
  if (local_24 < 0) {
    local_24 = 0;
  }
  iVar22 = iVar15 + 1 + local_8c;
  if (g_worldGrid.sizeY < iVar22) {
    iVar22 = (int)g_worldGrid.sizeY;
  }
  local_68 = iVar15 + 1 + local_7c;
  if (g_worldGrid.sizeX < local_68) {
    local_68 = (int)g_worldGrid.sizeX;
  }
  iVar16 = (local_68 - local_24) * (iVar22 - iVar23);
  iVar15 = -((st::storage_bit_cast<uint>(static_cast<uint32_t>(iVar16 * 0x14)) >> 2) + 3 & 0xfffffffc);
  puVar24 = (st_stack_frame + 4) + iVar15;
  local_1c = (st_stack_frame + 4) + iVar15;
  local_a8 = (st_stack_frame + 4) + iVar15;
  local_78 = iVar22;
  *(undefined4 *)((st_stack_frame + 4) + iVar15) = 0;
  if (STField<int>(param_1,0x1f5) == 0x43) {
    *(undefined4 *)((st_stack_frame + 0) + iVar15) = 0x60b096;
    iVar16 = iVar16 * -0x3c;
    puVar24 = (st_stack_frame + 4) + iVar16 + iVar15;
    local_1c = (st_stack_frame + 4) + iVar16 + iVar15;
    local_74 = reinterpret_cast<AnonShape_0060AEF0_F338F36E *>(((st_stack_frame + 4) + iVar16 + iVar15));
  }
  local_8 = 0xffffffff;
  local_a4 = 0;
  local_40 = iVar23;
  if (iVar23 < iVar22) {
    do {
      local_98 = local_24;
      if (local_24 < local_68) {
        do {
          local_3c = 0;
          do {
            sVar21 = (short)local_98;
            if (((((sVar21 < 0) || (g_worldGrid.sizeX <= sVar21)) ||
                 (sVar20 = (short)local_40, sVar20 < 0)) ||
                ((g_worldGrid.sizeY <= sVar20 || (sVar14 = (short)local_3c, sVar14 < 0)))) ||
               (g_worldGrid.sizeZ <= sVar14)) {
              pSVar26 = nullptr;
            }
            else {
              pSVar26 = reinterpret_cast<STFishC *>(STGridAt3D(g_worldGrid, sVar21, sVar20, sVar14).objects[0]);
            }
            if (pSVar26 != nullptr) {
              piVar7 = pSVar26->vtable->vfunc_F0;
              *(undefined4 *)(puVar24 + -4) = 0x60b15a;
              /* ST_CALLSITE[0060B154]: CALL dword ptr [EDX + 0xf0]; [STIndirectCallsiteApplier] exact slot 0xF0; mode=structural-presentation; signature=__thiscall;/undefined4;pointer:/STFishC */
              iVar15 = (*piVar7)(pSVar26);
              if (iVar15 != 0) {
                if (*(int *)&pSVar26->field_0x20 == 1000) {
                  pvVar8 = pSVar26->vtable->vfunc_2C;
                  *(undefined4 *)(puVar24 + -4) = 0x60b172;
                  /* ST_CALLSITE[0060B16F]: CALL dword ptr [EAX + 0x2c]; [STIndirectCallsiteApplier] exact slot 0x2C; mode=structural-presentation; signature=__thiscall;/dword;pointer:/STFishC */
                  dVar17 = (*pvVar8)(pSVar26);
                  if (*(int *)(&DAT_00791d68 + dVar17 * 4) == 1) {
                    bVar27 = false;
                    iVar15 = 0;
                    if (0 < local_a4) {
                      do {
                        if (*(int *)(local_a8 + iVar15 * 4) == pSVar26->field_0018) {
                          bVar27 = true;
                          break;
                        }
                        iVar15 = iVar15 + 1;
                      } while (iVar15 < local_a4);
                    }
                    if (bVar27) goto cf_continue_loop_0060B649;
                    *(undefined4 *)(local_a8 + local_a4 * 4) = pSVar26->field_0018;
                    local_a4 = local_a4 + 1;
                  }
                }
                uVar19 = pSVar26->field_0024;
                if (STField<int>(param_1,0x1f5) == 0x43) {
                  if ((uVar19 < 8) &&
                     ((g_playSystem_00802A38 == nullptr ||
                      (g_bulkInitializedRecords_008087C7[uVar19].field_0022 < 8)))) {
                    bVar4 = (byte)pSVar26->field_0024;
                    /* ST_PSEUDO[packed_or_unaligned_piece]: expected named packed member, bit extract/compose, or unaligned load */
                    _local_b8 = CONCAT31(uStack_b7,bVar4);
                    bVar5 = STField<byte>(param_1,0x1d9);
                    /* ST_PSEUDO[packed_or_unaligned_piece]: expected named packed member, bit extract/compose, or unaligned load */
                    _local_b4 = CONCAT31(uStack_b3,bVar5);
                    if (DAT_00808a8f == '\0') {
                      if (bVar4 == bVar5) {
LAB_0060b2ce:
                        iVar15 = 0;
                      }
                      else {
                        bVar6 = g_playerRelationMatrix[bVar4][bVar5];
                        if ((bVar6 == 0) && (g_playerRelationMatrix[bVar5][bVar4] == 0)) {
                          iVar15 = -2;
                        }
                        else if ((bVar6 == 1) && (g_playerRelationMatrix[bVar5][bVar4] == 0)) {
                          iVar15 = -1;
                        }
                        else if ((bVar6 == 0) && (g_playerRelationMatrix[bVar5][bVar4] == 1)) {
                          iVar15 = 1;
                        }
                        else {
                          if ((bVar6 != 1) || (g_playerRelationMatrix[bVar5][bVar4] != 1))
                          goto LAB_0060b2ce;
                          iVar15 = 2;
                        }
                      }
                      bVar27 = iVar15 < 0;
                    }
                    else {
                      bVar27 = g_bulkInitializedRecords_008087C7[bVar5].field_0023 !=
                               g_bulkInitializedRecords_008087C7[bVar4].field_0023;
                    }
                    if (bVar27) {
                      piVar9 = pSVar26->vtable->vfunc_F8;
                      *(undefined4 *)(puVar24 + -4) = 0x60b2eb;
                      /* ST_CALLSITE[0060B2E5]: CALL dword ptr [EDX + 0xf8]; [STIndirectCallsiteApplier] exact slot 0xF8; mode=structural-presentation; signature=__thiscall;/undefined4;pointer:/STFishC */
                      iVar15 = (*piVar9)(pSVar26);
                      if (iVar15 != 0) {
                        pAVar1 = local_74 + local_88;
                        pAVar1->field_0000 = pSVar26;
                        piVar10 = pSVar26->vtable->vfunc_78;
                        *(undefined4 *)(puVar24 + -4) = 0x60b30b;
                        /* ST_CALLSITE[0060B308]: CALL dword ptr [EDX + 0x78]; [STIndirectCallsiteApplier] exact slot 0x78; mode=structural-presentation; signature=__thiscall;/undefined4;pointer:/STFishC */
                        uVar18 = (*piVar10)(pSVar26);
                        *(undefined4 *)&pAVar1->field_0x4 = uVar18;
                        iVar15 = STField<int>(param_1,0x1ed);
                        iVar15 = STBiasedDiv16(iVar15, 0xc9); /* exact signed 16-bit grid-index division */
                        iVar23 = STField<int>(param_1,0x1e9);
                        iVar23 = STBiasedDiv16(iVar23, 0xc9); /* exact signed 16-bit grid-index division */
                        *(int *)(puVar24 + -4) = iVar15;
                        *(int *)(puVar24 + -8) = iVar23;
                        *(int *)(puVar24 + -0xc) = local_40;
                        *(int *)(puVar24 + -0x10) = local_98;
                        *(undefined4 *)(puVar24 + -0x14) = 0x60b382;

                        local_EAX_1165 =
                             st::fn_006ACF90(*(int *)(puVar24 + -0x10),*(int *)(puVar24 + -0xc),
                                          *(int *)(puVar24 + -8),*(int *)(puVar24 + -4));
                        pAVar1->field_0008 = local_EAX_1165;
                        pvVar8 = pSVar26->vtable->vfunc_2C;
                        *(undefined4 *)(puVar24 + -4) = 0x60b38c;
                        /* ST_CALLSITE[0060B389]: CALL dword ptr [EAX + 0x2c]; [STIndirectCallsiteApplier] exact slot 0x2C; mode=structural-presentation; signature=__thiscall;/dword;pointer:/STFishC */
                        dVar17 = (*pvVar8)(pSVar26);
                        if (dVar17 == 0x23) {
                          local_4c = local_4c + 1;
                        }
                        goto LAB_0060b643;
                      }
                    }
                  }
                }
                else {
                  if ((uVar19 < 8) &&
                     ((g_playSystem_00802A38 == nullptr ||
                      (g_bulkInitializedRecords_008087C7[uVar19].field_0022 < 8)))) {
                    bVar4 = (byte)pSVar26->field_0024;
                    /* ST_PSEUDO[packed_or_unaligned_piece]: expected named packed member, bit extract/compose, or unaligned load */
                    _local_c8 = CONCAT31(uStack_c7,bVar4);
                    bVar5 = STField<byte>(param_1,0x1d9);
                    /* ST_PSEUDO[packed_or_unaligned_piece]: expected named packed member, bit extract/compose, or unaligned load */
                    _local_c4 = CONCAT31(uStack_c3,bVar5);
                    if (DAT_00808a8f == '\0') {
                      if (bVar4 == bVar5) {
LAB_0060b48b:
                        iVar15 = 0;
                      }
                      else {
                        bVar6 = g_playerRelationMatrix[bVar4][bVar5];
                        if ((bVar6 == 0) && (g_playerRelationMatrix[bVar5][bVar4] == 0)) {
                          iVar15 = -2;
                        }
                        else if ((bVar6 == 1) && (g_playerRelationMatrix[bVar5][bVar4] == 0)) {
                          iVar15 = -1;
                        }
                        else if ((bVar6 == 0) && (g_playerRelationMatrix[bVar5][bVar4] == 1)) {
                          iVar15 = 1;
                        }
                        else {
                          if ((bVar6 != 1) || (g_playerRelationMatrix[bVar5][bVar4] != 1))
                          goto LAB_0060b48b;
                          iVar15 = 2;
                        }
                      }
                      bVar27 = iVar15 < 0;
                    }
                    else {
                      bVar27 = g_bulkInitializedRecords_008087C7[bVar5].field_0023 !=
                               g_bulkInitializedRecords_008087C7[bVar4].field_0023;
                    }
                    if (bVar27) {
                      piVar9 = pSVar26->vtable->vfunc_F8;
                      *(undefined4 *)(puVar24 + -4) = 0x60b4a4;
                      /* ST_CALLSITE[0060B49E]: CALL dword ptr [EDX + 0xf8]; [STIndirectCallsiteApplier] exact slot 0xF8; mode=structural-presentation; signature=__thiscall;/undefined4;pointer:/STFishC */
                      iVar15 = (*piVar9)(pSVar26);
                      if ((iVar15 != 0) && (STField<int>(param_1,0x1f5) != 0x4c)) {
                        *(STFishC **)(puVar24 + -4) = pSVar26;
                        *(undefined4 *)(puVar24 + -8) = 0x60b4c1;

                        st::fn_00403FE4(param_1,*(undefined4 **)(puVar24 + -4));
                        goto LAB_0060b643;
                      }
                      goto cf_continue_loop_0060B649;
                    }
                  }
                  if (STField<int>(param_1,0x1f5) == 0x4c) {
                    *(STFishC **)(puVar24 + -4) = pSVar26;
                    *(undefined4 *)(puVar24 + -8) = 0x60b4dd;

                    st::fn_00403FE4(param_1,*(undefined4 **)(puVar24 + -4));
                    *(int *)(puVar24 + -4) = local_40;
                    *(int *)(puVar24 + -8) = local_98;
                    *(int *)(puVar24 + -0xc) = local_8c;
                    *(int *)(puVar24 + -0x10) = local_7c;
                    *(undefined4 *)(puVar24 + -0x14) = 0x60b4f8;

                    iVar12 = st::fn_006ACF90(*(int *)(puVar24 + -0x10),*(int *)(puVar24 + -0xc),
                                          *(int *)(puVar24 + -8),*(int *)(puVar24 + -4));
                    uVar19 = STField<int>(param_1,0x1c) * 0x41c64e6d + 0x3039;
                    STField<uint>(param_1,0x1c) = uVar19;
                    *(short **)(puVar24 + -4) = local_34;
                    *(short **)(puVar24 + -8) = local_a0;
                    *(short **)(puVar24 + -0xc) = local_70;
                    *(undefined4 *)(puVar24 + -0x10) = 0x60b52f;
                    /* ST_CALLSITE[0060B52A]: CALL 0x004018c5; direct=004018C5 STFishC::sub_004162B0 */
                    st::fn_004018C5
                              (pSVar26,*(short **)(puVar24 + -0xc),*(short **)(puVar24 + -8),
                               *(short **)(puVar24 + -4));
                    pVVar11 = g_visibleClass_00802A88;
                    if (g_visibleClass_00802A88 != nullptr) {
                      iVar22 = (int)local_34[0];
                      iVar15 = (int)local_a0[0];
                      iVar23 = (int)local_70[0];
                      if ((DAT_0080874d == -1) || (g_visibleClass_00802A88->field_00F8 == 0)) {
LAB_0060b60e:
                        bVar27 = true;
                      }
                      else {
                        *(int **)(puVar24 + -4) = &local_d8;
                        *(int **)(puVar24 + -8) = local_d4;
                        *(int *)(puVar24 + -0xc) = iVar15;
                        *(int *)(puVar24 + -0x10) = iVar23;
                        *(int *)(puVar24 + -0x14) = g_visibleClass_00802A88->field_010C;
                        *(undefined4 *)(puVar24 + -0x18) = 0x60b58b;
                        /* ST_CALLSITE[0060B586]: CALL 0x00403f53; direct=00403F53 VisibleClassTy::sub_00558C00 */
                        st::fn_00403F53
                                  (g_visibleClass_00802A88,
                                   *(VisibleClassTy_sub_00558C00_param_1Enum *)(puVar24 + -0x14),
                                   *(int *)(puVar24 + -0x10),*(int *)(puVar24 + -0xc),
                                   *(int **)(puVar24 + -8),*(int **)(puVar24 + -4));
                        if ((iVar22 < 0) || (4 < iVar22)) goto LAB_0060b60e;
                        if ((((local_d4[0] < 0) || (pVVar11->field_0030 <= local_d4[0])) ||
                            (local_d8 + g_centeredOffsets5[iVar22] < 0)) ||
                           (pVVar11->field_0034 <= local_d8 + g_centeredOffsets5[iVar22])) {
                          bVar27 = false;
                        }
                        else {
                          bVar27 = true;
                        }
                        if ((bVar27) && (pVVar11->field_004C != nullptr)) {
                          bVar27 = pVVar11->field_004C
                                   [local_d4[0] +
                                    (g_centeredOffsets5[iVar22] + local_d8) * pVVar11->field_0030]
                                   != 0;
                        }
                        else {
                          bVar27 = true;
                        }
                      }
                      if (bVar27) {
                        pvVar8 = pSVar26->vtable->vfunc_2C;
                        *(undefined4 *)(puVar24 + -4) = 0x60b61e;
                        /* ST_CALLSITE[0060B61B]: CALL dword ptr [EDX + 0x2c]; [STIndirectCallsiteApplier] exact slot 0x2C; mode=structural-presentation; signature=__thiscall;/dword;pointer:/STFishC */
                        dVar17 = (*pvVar8)(pSVar26);
                        iVar15 = *(int *)(&DAT_00791d68 + dVar17 * 4);
                        *(uint *)(puVar24 + -4) = iVar12 + (uVar19 >> 0x10) % (iVar12 * 3 + 1U);
                        if (iVar15 == 1) {
                          *(undefined4 *)(puVar24 + -8) = 1;
                        }
                        else {
                          *(undefined4 *)(puVar24 + -8) = 0;
                        }
                        *(undefined4 *)(puVar24 + -0xc) = 0x60b63a;

                        uVar15 = st::fn_004052CC(reinterpret_cast<STT3DSprC *>(&pSVar26->field_01D5));
                        *(int *)(puVar24 + -0xc) = uVar15;
                        *(undefined4 *)(puVar24 + -0x10) = 0x60b640;
                        st::fn_00405CDB(*(uint *)(puVar24 + -0xc),*(uint *)(puVar24 + -8),
                                           *(int *)(puVar24 + -4));
                      }
                    }
LAB_0060b643:
                    local_88 = local_88 + 1;
                  }
                }
              }
            }
cf_continue_loop_0060B649:
            local_3c = local_3c + 1;
          } while (local_3c < 5);
          local_98 = local_98 + 1;
          iVar22 = local_78;
        } while (local_98 < local_68);
      }
      local_40 = local_40 + 1;
    } while (local_40 < iVar22);
  }
  if (STField<int>(param_1,0x1f5) == 0x43) {
    puVar25 = puVar24;
    if (local_4c != 0) {
      *(undefined4 *)(puVar24 + -4) = 0x60b6b6;
      iVar15 = local_4c * -0xc;
      local_1c = puVar24 + iVar15;
      local_ac = puVar24 + iVar15;
      local_8 = 0xffffffff;
      iVar23 = 0;
      local_4c = 0;
      local_6c = 0;
      puVar25 = puVar24 + iVar15;
      puVar12 = puVar24 + iVar15;
      puVar13 = puVar24 + iVar15;
      if (0 < local_88) {
        do {
          local_1c = puVar13;
          local_ac = puVar12;
          pAVar1 = local_74 + local_6c;
          pSVar26 = pAVar1->field_0000;
          pvVar8 = pSVar26->vtable->vfunc_2C;
          *(undefined4 *)(puVar24 + iVar15 + -4) = 0x60b6ed;
          /* ST_CALLSITE[0060B6EA]: CALL dword ptr [EAX + 0x2c]; [STIndirectCallsiteApplier] exact slot 0x2C; mode=structural-presentation; signature=__thiscall;/undefined4;pointer:/void */
          dVar17 = (*pvVar8)(pSVar26);
          if (dVar17 == 0x23) {
            pAVar1->field_0008 = 0;
            *(STFishC **)(puVar24 + iVar15 + -4) = pSVar26;
            *(undefined4 *)(puVar24 + iVar15 + -8) = 0x60b705;

            st::fn_00403FE4(param_1,*(undefined4 **)(puVar24 + iVar15 + -4));
            puVar2 = reinterpret_cast<uint *>((local_ac + iVar23 * 0xc));
            *puVar2 = st::machine_word_boundary_cast<uint>(pAVar1->field_0000);
            puVar2[1] = *(undefined4 *)&pAVar1->field_0x4;
            puVar2[2] = pAVar1->field_0008;
            iVar23 = iVar23 + 1;
            local_4c = iVar23;
          }
          local_6c = local_6c + 1;
          puVar25 = puVar24 + iVar15;
          puVar12 = local_ac;
          puVar13 = local_1c;
        } while (local_6c < local_88);
      }
    }
    iVar15 = 0;
    if (0 < local_88) {
      do {
        local_80 = 0;
        if (0 < iVar15) {
          do {
            pAVar1 = local_74 + iVar15;
            pAVar3 = local_74 + local_80;
            iVar23 = pAVar3->field_0008;
            if (pAVar1->field_0008 < iVar23) {
              uVar18 = *(undefined4 *)&pAVar3->field_0x4;
              pSVar26 = pAVar3->field_0000;
              pAVar3->field_0008 = pAVar1->field_0008;
              *(undefined4 *)&pAVar3->field_0x4 = *(undefined4 *)&pAVar1->field_0x4;
              pAVar3->field_0000 = pAVar1->field_0000;
              pAVar1->field_0008 = iVar23;
              *(undefined4 *)&pAVar1->field_0x4 = uVar18;
              pAVar1->field_0000 = pSVar26;
              local_58 = uVar18;
            }
            local_80 = local_80 + 1;
          } while (local_80 < iVar15);
        }
        iVar15 = iVar15 + 1;
      } while (iVar15 < local_88);
    }
    local_84 = 0;
    local_6c = 0;
    if (0 < local_88) {
      do {
        pSVar26 = local_74[local_6c].field_0000;
        local_48 = 1;
        pvVar8 = pSVar26->vtable->vfunc_2C;
        *(undefined4 *)(puVar25 + -4) = 0x60b7c4;
        /* ST_CALLSITE[0060B7C1]: CALL dword ptr [EDX + 0x2c] */
        dVar17 = (*pvVar8)(pSVar26);
        if (((dVar17 != 0x23) && (local_4c != 0)) && (iVar15 = 0, 0 < local_4c)) {
          do {
            this = *(void **)(local_ac + iVar15 * 0xc);
            if ((STField<int>(this,0x24) == pSVar26->field_0024) &&
               (STField<int>(this,0x72e) != 0)) {
              *(short **)(puVar25 + -4) = local_20;
              *(short **)(puVar25 + -8) = local_94;
              *(short **)(puVar25 + -0xc) = local_50;
              *(undefined4 *)(puVar25 + -0x10) = 0x60b816;
              st::fn_004031E3(pSVar26,*(uint **)(puVar25 + -0xc),*(short **)(puVar25 + -8),
                                 *(short **)(puVar25 + -4));
              *(short **)(puVar25 + -4) = local_28;
              *(short **)(puVar25 + -8) = local_9c;
              *(short **)(puVar25 + -0xc) = local_60;
              *(undefined4 *)(puVar25 + -0x10) = 0x60b82c;
              st::fn_004031E3(this,*(uint **)(puVar25 + -0xc),*(short **)(puVar25 + -8),
                                 *(short **)(puVar25 + -4));
              *(int *)(puVar25 + -4) = (int)local_28[0];
              *(int *)(puVar25 + -8) = (int)local_9c[0];
              *(int *)(puVar25 + -0xc) = (int)local_60[0];
              *(int *)(puVar25 + -0x10) = (int)local_20[0];
              *(int *)(puVar25 + -0x14) = (int)local_94[0];
              *(int *)(puVar25 + -0x18) = (int)local_50[0];
              *(undefined4 *)(puVar25 + -0x1c) = 0x60b855;

              iVar19 = st::fn_006ACF0D(*(int *)(puVar25 + -0x18),*(int *)(puVar25 + -0x14),
                                    *(int *)(puVar25 + -0x10),*(int *)(puVar25 + -0xc),
                                    *(int *)(puVar25 + -8),*(int *)(puVar25 + -4));
              if (iVar19 < 0x3ee) {
                local_48 = 0;
                break;
              }
            }
            iVar15 = iVar15 + 1;
          } while (iVar15 < local_4c);
        }
        if ((local_48 != 0) && (local_74[local_6c].field_0008 != 0)) {
          *(short **)(puVar25 + -4) = local_20;
          *(short **)(puVar25 + -8) = local_94;
          *(short **)(puVar25 + -0xc) = local_50;
          *(undefined4 *)(puVar25 + -0x10) = 0x60b8c7;
          /* ST_CALLSITE[0060B8C2]: CALL 0x004018c5; direct=004018C5 STFishC::sub_004162B0 */
          st::fn_004018C5
                    (pSVar26,*(short **)(puVar25 + -0xc),*(short **)(puVar25 + -8),
                     *(short **)(puVar25 + -4));
          *(int *)(puVar25 + -4) = (int)local_94[0];
          *(int *)(puVar25 + -8) = (int)local_50[0];
          *(int *)(puVar25 + -0xc) = local_8c;
          *(int *)(puVar25 + -0x10) = local_7c;
          *(undefined4 *)(puVar25 + -0x14) = 0x60b8e4;

          local_EAX_2543 =
               st::fn_006ACF90(*(int *)(puVar25 + -0x10),*(int *)(puVar25 + -0xc),
                            *(int *)(puVar25 + -8),*(int *)(puVar25 + -4));
          uVar19 = STField<int>(param_1,0x1c) * 0x41c64e6d + 0x3039;
          STField<uint>(param_1,0x1c) = uVar19;
          *(uint *)(puVar25 + -4) = local_EAX_2543 + (uVar19 >> 0x10) % (local_EAX_2543 * 3 + 1U);
          *(undefined4 *)(puVar25 + -8) = 0x60b916;

          local_EAX_2593 = st::fn_004052CC(reinterpret_cast<STT3DSprC *>(&pSVar26->field_01D5));
          *(int *)(puVar25 + -8) = local_EAX_2593;
          *(undefined4 *)(puVar25 + -0xc) = 0x60b91c;
          st::fn_0040123F(*(uint *)(puVar25 + -8),*(int *)(puVar25 + -4));
          *(STFishC **)(puVar25 + -4) = pSVar26;
          *(undefined4 *)(puVar25 + -8) = 0x60b927;

          st::fn_00403FE4(param_1,*(undefined4 **)(puVar25 + -4));
          if (g_sndUnderAttMeneg_00811798 != nullptr) {
            pvVar8 = pSVar26->vtable->vfunc_2C;
            *(undefined4 *)(puVar25 + -4) = 0x60b937;
            /* ST_CALLSITE[0060B934]: CALL dword ptr [EDX + 0x2c] */
            dVar17 = (*pvVar8)(pSVar26);
            *(dword *)(puVar25 + -4) = dVar17;
            *(undefined4 *)(puVar25 + -8) = pSVar26->field_0024;
            *(int *)(puVar25 + -0xc) = local_8c;
            *(int *)(puVar25 + -0x10) = local_7c;
            *(undefined4 *)(puVar25 + -0x14) = 0x60b952;
            /* ST_CALLSITE[0060B94D]: CALL 0x00401bbd; direct=00401BBD SndUnderAttMenegC::sub_006211E0 */
            st::fn_00401BBD
                      (g_sndUnderAttMeneg_00811798,*(int *)(puVar25 + -0x10),
                       *(int *)(puVar25 + -0xc),*(uint *)(puVar25 + -8));
          }
          local_84 = local_84 + 1;
          if (9 < local_84) {
            ExceptionList = local_14;
            return local_88;
          }
        }
        local_6c = local_6c + 1;
      } while (local_6c < local_88);
    }
  }
  ExceptionList = local_14;
  return local_88;
}

// 0060BC80 FUN_0060bc80
#line 4 "decomp/ST.exe/functions/0060BC80/decomp.c"
/* [STAbiConsistencyApplier] stack_parameter_width target=parameter:2: parameter=/ushort Evidence:
   entry-use width=/ushort; unmasked_dword_reads=0; evidence=0060BC83 MOV EAX,dword ptr [EBP + 0xc];
   first-use mask */

void __thiscall st::fn_0060BC80(void *this,undefined4 param_1,ushort param_2)

{
  STField<undefined4>(this,0x1d9) = param_1;
  STField<uint>(this,0x205) = (uint)param_2;
  return;
}

// 0060BCB0 FUN_0060bcb0
#line 4 "decomp/ST.exe/functions/0060BCB0/decomp.c"
/* [STReturnSemanticsApplier] ignored_eax_void.
   Evidence: all observed direct callers ignore the return register (ignored=2, used=0), and
   decompilation contains no value return */

void __thiscall st::fn_0060BCB0(void *this,int param_1)

{
  int local_24 [8];

  memset(local_24, 0, 0x20); /* compiler bulk-zero initialization */
  if (param_1 < 0) {
    param_1 = 0;
  }
  if (STField<undefined4 *>(this,0x221) != nullptr) {
    local_24[2] = STField<undefined4>(this,0x201);
    local_24[3] = 4;
    local_24[4] = 0x123;
    local_24[5] = param_1;
    /* ST_CALLSITE[0060BCF9]: CALL dword ptr [EAX]; [STIndirectCallsiteApplier] exact slot 0x0; mode=structural-presentation; signature=__thiscall;/undefined4;pointer:/void;/undefined4 */
    /* ST_PSEUDO[raw_indirect_call]: expected typed vtable or function-table callback call with the machine-proven calling convention */
    (**(code **)*STField<undefined4 *>(this,0x221))(local_24);
  }
  return;
}

// 0060BD30 FUN_0060bd30
#line 4 "decomp/ST.exe/functions/0060BD30/decomp.c"
/* [STReturnSemanticsApplier] ignored_eax_void.
   Evidence: all observed direct callers ignore the return register (ignored=2, used=0, unknown=0),
   and decompilation contains no value return */

void __thiscall st::fn_0060BD30(void *this,undefined4 *param_1,undefined4 param_2)

{
  int iVar1;
  undefined4 **ppuVar2;
  undefined4 *local_40 [8];
  uint local_20 [3];
  ushort local_14;
  ushort local_12;
  uint local_c;
  ppuVar2 = local_40;
  for (iVar1 = 8; iVar1 != 0; iVar1 = iVar1 + -1) {
    *ppuVar2 = nullptr;
    ppuVar2 = ppuVar2 + 1;
  }
  memset(local_20, 0, 0x1c); /* compiler bulk-zero initialization */
  local_40[3] = (undefined4 *)0x4;
  local_c = 0;
  local_40[4] = (undefined4 *)0x110;
  local_40[2] = (undefined4 *)param_1[6];
  local_20[2] = STField<undefined4>(this,0x1d9);
  local_14 = STField<undefined2>(this,0x205);
  local_12 = STField<undefined2>(this,0x201);
  local_20[1] = STField<undefined4>(this,0x1f5);
  local_20[0] = param_2;
  local_40[5] = local_20;
  /* ST_CALLSITE[0060BDA7]: CALL dword ptr [EDX]; [STIndirectCallsiteApplier] exact slot 0x0; mode=structural-presentation; signature=__thiscall;/undefined4;pointer:/void;/undefined4;/undefined4;/undefined4 */
  /* ST_PSEUDO[raw_indirect_call]: expected typed vtable or function-table callback call with the machine-proven calling convention */
  (**(code **)*param_1)(local_40);
  return;
}

// 0060BDD0 FUN_0060bdd0
#line 4 "decomp/ST.exe/functions/0060BDD0/decomp.c"
undefined4 __thiscall st::fn_0060BDD0(void *this,undefined4 *param_1)

{
  byte bVar1;
  int iVar2;
  int **ppiVar3;
  int *local_58 [6];
  uint local_40;
  int local_38 [3];
  ushort local_2c;
  ushort local_2a;
  int local_1c;
  uint local_18;
  uint local_14;
  int local_10;
  uint local_c;
  uint local_8;
  ppiVar3 = local_58;
  for (iVar2 = 8; iVar2 != 0; iVar2 = iVar2 + -1) {
    *ppiVar3 = nullptr;
    ppiVar3 = ppiVar3 + 1;
  }
  memset(local_38, 0, 0x1c); /* compiler bulk-zero initialization */
  local_58[3] = (int *)0x4;
  local_58[2] = (int *)param_1[6];
  local_38[1] = STField<undefined4>(this,0x1f5);
  switch(local_38[1]) {
  case 0x42:
    local_38[2] = STField<undefined4>(this,0x1d9);
    local_38[0] = DAT_007e67b0;
    local_38[1] = 0x42;
    /* ST_CALLSITE[0060BE96]: CALL 0x004049b7; direct=004049B7 LookupRecordByte */
    bVar1 = st::fn_004049B7(((char *)param_1)[9]);
    if (bVar1 == 3) {
      iVar2 = st::fn_0040186B(param_1[9],0x6a);
    }
    else {
      iVar2 = st::fn_0040186B(param_1[9],0x2d);
    }
    if (iVar2 != 0) {
      local_38[0] = local_38[0] - (STSignedDiv4(local_38[0]));
    }
    local_2c = STField<undefined2>(this,0x205);
    local_2a = STField<undefined2>(this,0x201);
    local_58[5] = local_38;
    local_58[4] = (int *)0x110;
    break;
  case 0x43:
    local_10 = STField<int>(this,0x1d9);
    local_c = 100;
    local_8 = 0;
    local_58[4] = (int *)0x121;
    local_58[5] = &local_10;
    break;
  case 0x4c:
    local_1c = STField<int>(this,0x1d9);
    local_58[5] = &local_1c;
    local_14 = 0x19;
    local_18 = 0x41;
    local_58[4] = (int *)0x122;
    break;
  case 0x65:
    local_38[2] = STField<undefined4>(this,0x1d9);
    local_2c = STField<undefined2>(this,0x205);
    local_2a = STField<undefined2>(this,0x201);
    local_38[0] = DAT_007e67c4;
    local_38[1] = 0x65;
    local_58[4] = (int *)0x110;
    local_58[5] = local_38;
  }
  /* ST_CALLSITE[0060BF48]: CALL dword ptr [EDX]; [STIndirectCallsiteApplier] exact slot 0x0; mode=structural-presentation; signature=__thiscall;/void;pointer:/void;/undefined4 */
  STStructuralVirtualCall<void>(param_1, 0x0, local_58);
  return local_40;
}

// 0060C020 FUN_0060c020
#line 4 "decomp/ST.exe/functions/0060C020/decomp.c"
/* [STPrototypeApplier] Propagated return.
   Evidence: 0060C020 returns return of Library::DKW::LIB::FUN_006acf50 @ 0060C147 */

int __thiscall st::fn_0060C020(void *this,uint *param_1)

{
  undefined4 *allocation;
  int iVar1;
  uint uVar2;
  byte *puVar3;
  uint *puVar4;
  byte *puVar5;
  uint *puVar6;
  uint *local_1c;
  AnonShape_0060C020_72526BDF *local_18;
  undefined4 *local_14;
  uint local_10;
  uint local_c;
  uint local_8;

  local_8 = 0x83;
  local_18 = static_cast<AnonShape_0060C020_72526BDF *>(this);
  allocation = (undefined4 *)st::fn_006AAC70(0x83);
  STField<undefined4>(this,0x1e1) = 2;
  if (this == nullptr) {
    puVar3 = nullptr;
  }
  else {
    puVar3 = (byte *)((int)this + 0x1d5);
  }
  puVar5 = reinterpret_cast<byte *>((allocation));
  for (iVar1 = 0x20; iVar1 != 0; iVar1 = iVar1 + -1) {
    *puVar5 = *puVar3;
    puVar3 = reinterpret_cast<byte *>((puVar3 + 1));
    puVar5 = reinterpret_cast<byte *>((puVar5 + 1));
  }
  *(undefined2 *)puVar5 = *(undefined2 *)puVar3;
  STField<undefined1>(puVar5,2) = STField<undefined1>(puVar3,2);
  if (local_18->field_0234 != nullptr) {
    local_14 = (undefined4 *)st::fn_006B0020(local_18->field_0234,reinterpret_cast<int *>(&local_c));
    uVar2 = local_c + 0x87;
    local_8 = uVar2;
    allocation = (undefined4 *)st::fn_006ACF50(allocation,uVar2);
    *(uint *)((int)allocation + uVar2 + (-4 - local_c)) = local_c;
    puVar3 = reinterpret_cast<byte *>((local_14));
    puVar5 = (byte *)((int)allocation + (local_8 - local_c));
    memmove(puVar5, puVar3, local_c); /* compiler REP MOVS byte copy */
    st::fn_006AB060(&local_14);
    if ((local_18->field_023C != 0) && (local_18->field_0244 != 0)) {
      local_1c = (uint *)st::fn_0040479B(local_18,&local_10);
      if (local_1c != nullptr) {
        uVar2 = local_8 + 4 + local_10;
        local_8 = uVar2;
        allocation = (undefined4 *)st::fn_006ACF50(allocation,uVar2);
        puVar6 = (uint *)((int)allocation + uVar2 + (-4 - local_10));
        *puVar6 = local_10;
        puVar4 = local_1c;
        for (uVar2 = local_10 >> 2; puVar6 = puVar6 + 1, uVar2 != 0; uVar2 = uVar2 - 1) {
          *puVar6 = *puVar4;
          puVar4 = puVar4 + 1;
        }
        for (local_10 = local_10 & 3; local_10 != 0; local_10 = local_10 - 1) {
          *(char *)puVar6 = (char)*puVar4;
          puVar4 = (uint *)((int)puVar4 + 1);
          puVar6 = (uint *)((int)puVar6 + 1);
        }
        st::fn_006AB060(&local_1c);
      }
    }
  }
  if (param_1 != nullptr) {
    *param_1 = local_8;
  }
  return (int)allocation;
}

// 0060C2D0 FUN_0060c2d0
#line 4 "decomp/ST.exe/functions/0060C2D0/decomp.c"
/* [STReturnSemanticsApplier] ignored_eax_void.
   Evidence: all observed direct callers ignore the return register (ignored=3, used=0, unknown=0),
   and decompilation contains no value return */

void __fastcall st::fn_0060C2D0(STJellyGunC *param_1)

{
  int iVar1;
  STJellyGunC *local_8;

  local_8 = param_1;

  iVar1 = st::fn_006E62D0
                    (g_playSystem_00802A38,
                     (RecoveredRecordView_005EFAE0_855D930D *)param_1->field_0201,reinterpret_cast<int *>(&local_8));
  if ((iVar1 != -4) && (local_8 != nullptr)) {
    param_1->field_0221 = st::machine_word_boundary_cast<undefined4>(local_8);
    return;
  }

  st::fn_00401CC1(reinterpret_cast<RecoveredRecord_006099A0_C28E2104 *>(param_1));
  return;
}

// 0060C320 FUN_0060c320
#line 4 "decomp/ST.exe/functions/0060C320/decomp.c"
/* WARNING: Function: __alloca_probe replaced with injection: alloca_probe */
/* WARNING: Unable to track spacebase fully for stack */
/* WARNING: Type propagation algorithm not settling */

int __fastcall st::fn_0060C320(void *param_1)

{
  uint *puVar1;
  uint *puVar2;
  byte bVar3;
  byte bVar4;
  byte bVar5;
  code *pcVar6;
  uint uVar7;
  uint uVar8;
  void *this;
  void **ppvVar9;
  int iVar10;
  int iVar11;
  int iVar12;
  int iVar14;
  int iVar13;
  short sVar15;
  short sVar16;
  int iVar17;
  int iVar18;
  STWorldObject *this_00;
  short sVar19;
  bool bVar20;
  undefined4 auStack_c0 [2];
  ushort auStack_b8 [2];
  int iStack_b4;
  ushort auStack_b0 [2];
  int aiStack_ac [3];
  short local_80 [2];
  int local_7c;
  int local_74;
  int local_6c;
  byte *local_68;
  int local_64;
  int local_5c;
  int local_58;
  short local_54 [4];
  uint local_4c;
  int local_44;
  int local_40;
  int local_3c;
  int local_2c;
  short local_28 [4];
  int local_20;
  byte *local_1c;
  void *local_14;
  byte *puStack_10;
  undefined *puStack_c;
  uint local_8;
  puStack_c = (undefined *)&DAT_0079cd68;
  puStack_10 = (byte *)&st_image_0072D964;
  local_14 = ExceptionList;
  local_64 = 0;
  local_74 = 0;
  local_2c = 0;
  iVar11 = STField<int>(param_1,0x1e9);
  local_5c = STBiasedDiv16(iVar11, 0xc9); /* exact signed 16-bit grid-index division */
  iVar11 = STField<int>(param_1,0x1ed);
  local_6c = STBiasedDiv16(iVar11, 0xc9); /* exact signed 16-bit grid-index division */
  iVar11 = STField<int>(param_1,0x24c);
  iVar18 = local_6c - iVar11;
  if (iVar18 < 0) {
    local_64 = -iVar18;
    iVar18 = 0;
  }
  local_20 = local_5c - iVar11;
  if (local_20 < 0) {
    local_44 = -local_20;
    local_20 = 0;
  }
  else {
    local_44 = 0;
  }
  local_6c = iVar11 + 1 + local_6c;
  iVar10 = (int)g_worldGrid.sizeY;
  if (iVar10 < local_6c) {
    local_6c = iVar10;
  }
  local_5c = iVar11 + 1 + local_5c;
  iVar11 = (int)g_worldGrid.sizeX;
  if (iVar11 < local_5c) {
    local_5c = iVar11;
  }
  iVar11 = (local_5c - local_20) * (local_6c - iVar18);
  aiStack_ac[2] = 0x60c437;
  local_1c = reinterpret_cast<byte *>((local_80 + iVar11 * -0x1e + -0x10));
  local_68 = reinterpret_cast<byte *>((local_80 + iVar11 * -0x1e + -0x10));
  local_8 = 0xffffffff;
  local_40 = iVar18;
  ExceptionList = &local_14;
  ppvVar9 = &local_14;
  if (iVar18 < local_6c) {
    do {
      local_7c = local_20;
      local_58 = local_44;
      iVar10 = local_20;
      local_40 = iVar18;
      if (local_20 < local_5c) {
        do {
          local_3c = 0;
          local_7c = iVar10;
          do {
            iVar17 = local_3c;
            if ((&DAT_007abc64)[local_64 + local_58 * 0xf] != '\0') {
              sVar19 = (short)iVar10;
              if (((((sVar19 < 0) || (g_worldGrid.sizeX <= sVar19)) ||
                   (sVar15 = (short)iVar18, sVar15 < 0)) ||
                  ((g_worldGrid.sizeY <= sVar15 || (sVar16 = (short)local_3c, sVar16 < 0)))) ||
                 (g_worldGrid.sizeZ <= sVar16)) {
                this_00 = nullptr;
              }
              else {
                this_00 = STGridAt3D(g_worldGrid, sVar19, sVar15, sVar16).objects[0];
              }
              if (this_00 != nullptr) {
                pcVar6 = (code *)this_00->vtable[5].slots_00_28[0];
                aiStack_ac[iVar11 * 0xfffffff1U + 2] = 0x60c4f6;
                /* ST_CALLSITE[0060C4F0]: CALL dword ptr [EDX + 0xf0]; [STIndirectCallsiteApplier] exact slot 0xF0; mode=machine-word; signature=__thiscall;/undefined4;pointer:/SubmarineTitans/Recovered/GlobalRecords/STWorldObject */
                iVar12 = (*pcVar6)(this_00);
                iVar18 = local_40;
                if (((iVar12 != 0) && (st::machine_word_boundary_cast<uint>(this_00[1].vtable) < st::machine_word_boundary_cast<uint>((STWorldObjectVTable *)0x8))) &&
                   ((g_playSystem_00802A38 == nullptr ||
                    (g_bulkInitializedRecords_008087C7[(int)this_00[1].vtable].field_0022 < 8)))) {
                  bVar3 = *(byte *)&this_00[1].vtable;
                  bVar4 = STField<byte>(param_1,0x1d9);
                  if (DAT_00808a8f == '\0') {
                    if (bVar3 == bVar4) {
LAB_0060c5f5:
                      iVar12 = 0;
                    }
                    else {
                      bVar5 = g_playerRelationMatrix[bVar3][bVar4];
                      if ((bVar5 == 0) && (g_playerRelationMatrix[bVar4][bVar3] == 0)) {
                        iVar12 = -2;
                      }
                      else if ((bVar5 == 1) && (g_playerRelationMatrix[bVar4][bVar3] == 0)) {
                        iVar12 = -1;
                      }
                      else if ((bVar5 == 0) && (g_playerRelationMatrix[bVar4][bVar3] == 1)) {
                        iVar12 = 1;
                      }
                      else {
                        if ((bVar5 != 1) || (g_playerRelationMatrix[bVar4][bVar3] != 1))
                        goto LAB_0060c5f5;
                        iVar12 = 2;
                      }
                    }
                    bVar20 = iVar12 < 0;
                  }
                  else {
                    bVar20 = g_bulkInitializedRecords_008087C7[bVar4].field_0023 !=
                             g_bulkInitializedRecords_008087C7[bVar3].field_0023;
                  }
                  if (bVar20) {
                    pcVar6 = (code *)this_00->vtable[5].slots_00_28[2];
                    aiStack_ac[iVar11 * 0xfffffff1U + 2] = 0x60c612;
                    /* ST_CALLSITE[0060C60C]: CALL dword ptr [EAX + 0xf8]; [STIndirectCallsiteApplier] exact slot 0xF8; mode=machine-word; signature=__thiscall;/undefined4;pointer:/SubmarineTitans/Recovered/GlobalRecords/STWorldObject */
                    iVar14 = (*pcVar6)(this_00);
                    iVar12 = local_74;
                    iVar18 = local_40;
                    if (iVar14 != 0) {
                      puVar1 = reinterpret_cast<uint *>((local_68 + local_74 * 0xc));
                      *puVar1 = st::machine_word_boundary_cast<uint>(this_00);
                      pcVar6 = (code *)this_00->vtable[2].slots_00_28[6];
                      aiStack_ac[iVar11 * 0xfffffff1U + 2] = 0x60c62f;
                      /* ST_CALLSITE[0060C62C]: CALL dword ptr [EAX + 0x78]; [STIndirectCallsiteApplier] exact slot 0x78; mode=machine-word; signature=__thiscall;/undefined4;pointer:/SubmarineTitans/Recovered/GlobalRecords/STWorldObject */
                      iVar14 = (*pcVar6)(this_00);
                      iVar14 = iVar14 + 1;
                      iVar18 = local_40;
                      iVar17 = local_3c;
                      iVar10 = local_7c;
                      if (0 < iVar14) {
                        puVar1[1] = iVar14;
                        iVar18 = STField<int>(param_1,0x1ed);
                        iVar18 = STBiasedDiv16(iVar18, 0xc9); /* exact signed 16-bit grid-index division */
                        iVar10 = STField<int>(param_1,0x1e9);
                        iVar10 = STBiasedDiv16(iVar10, 0xc9); /* exact signed 16-bit grid-index division */
                        aiStack_ac[iVar11 * 0xfffffff1U + 2] = iVar18;
                        aiStack_ac[iVar11 * 0xfffffff1U + 1] = iVar10;
                        aiStack_ac[iVar11 * -0xf] = local_40;
                        *(int *)(auStack_b0 + iVar11 * -0x1e) = local_7c;
                        (&iStack_b4)[iVar11 * -0xf] = 0x60c6b4;
                        iVar13 = st::fn_006ACF90(*(int *)(auStack_b0 + iVar11 * -0x1e),
                                              aiStack_ac[iVar11 * -0xf],
                                              aiStack_ac[iVar11 * 0xfffffff1U + 1],
                                              aiStack_ac[iVar11 * 0xfffffff1U + 2]);
                        puVar1[2] = iVar13;
                        local_2c = local_2c + iVar14;
                        local_74 = iVar12 + 1;
                        iVar18 = local_40;
                        iVar17 = local_3c;
                        iVar10 = local_7c;
                      }
                    }
                  }
                }
              }
            }
            local_3c = iVar17 + 1;
          } while (iVar17 + 1 < 5);
          iVar10 = iVar10 + 1;
          local_7c = iVar10;
          local_58 = local_58 + 1;
        } while (iVar10 < local_5c);
      }
      iVar18 = iVar18 + 1;
      local_40 = iVar18;
      local_64 = local_64 + 1;
      ppvVar9 = (void **)ExceptionList;
    } while (iVar18 < local_6c);
  }
  ExceptionList = ppvVar9;
  if (local_2c != 0) {
    iVar18 = 0;
    if (0 < local_74) {
      do {
        local_64 = 0;
        if (0 < iVar18) {
          do {
            puVar1 = reinterpret_cast<uint *>((local_68 + iVar18 * 0xc));
            puVar2 = reinterpret_cast<uint *>((local_68 + local_64 * 0xc));
            iVar10 = puVar2[2];
            if (iVar10 < (int)puVar1[2]) {
              uVar7 = puVar2[1];
              local_4c = uVar7;
              uVar8 = *puVar2;
              puVar2[2] = puVar1[2];
              puVar2[1] = puVar1[1];
              *puVar2 = *puVar1;
              puVar1[2] = iVar10;
              puVar1[1] = uVar7;
              *puVar1 = uVar8;
            }
            local_64 = local_64 + 1;
          } while (local_64 < iVar18);
        }
        iVar18 = iVar18 + 1;
      } while (iVar18 < local_74);
    }
    local_58 = 0;
    if (0 < local_74) {
      do {
        iVar18 = *(int *)((int)(local_68 + local_58 * 0xc) + 4);
        iVar10 = STField<int>(param_1,0x209);
        bVar20 = iVar10 <= iVar18;
        if (bVar20) {
          iVar18 = iVar18 - iVar10;
        }
        this = *(void **)(local_68 + local_58 * 0xc);
        aiStack_ac[iVar11 * 0xfffffff1U + 2] = (int)local_28;
        aiStack_ac[iVar11 * 0xfffffff1U + 1] = (int)local_80;
        aiStack_ac[iVar11 * -0xf] = (int)local_54;
        (auStack_b0 + iVar11 * -0x1e)[0] = 0xc7b4;
        (auStack_b0 + iVar11 * -0x1e)[1] = 0x60;
        st::fn_004031E3(this,(uint *)aiStack_ac[iVar11 * -0xf],
                           (short *)aiStack_ac[iVar11 * 0xfffffff1U + 1],
                           (short *)aiStack_ac[iVar11 * 0xfffffff1U + 2]);
        aiStack_ac[iVar11 * 0xfffffff1U + 2] = (int)local_28[0];
        aiStack_ac[iVar11 * 0xfffffff1U + 1] = (int)local_80[0];
        aiStack_ac[iVar11 * -0xf] = (int)local_54[0];
        *(int *)(auStack_b0 + iVar11 * -0x1e) = STField<int>(param_1,0x1f1) + 0xb4;
        (&iStack_b4)[iVar11 * -0xf] = STField<int>(param_1,0x1ed) + 100;
        *(int *)(auStack_b8 + iVar11 * -0x1e) = STField<int>(param_1,0x1e9) + 100;
        auStack_c0[iVar11 * -0xf + 1] = STField<undefined4>(param_1,0x1d9);
        auStack_c0[iVar11 * -0xf] = 0x60c7f6;
        st::fn_00402A86(auStack_c0[iVar11 * -0xf + 1],auStack_b8[iVar11 * -0x1e],
                           *(ushort *)(&iStack_b4 + iVar11 * -0xf),auStack_b0[iVar11 * -0x1e],
                           (short)aiStack_ac[iVar11 * -0xf],
                           (short)aiStack_ac[iVar11 * 0xfffffff1U + 1],
                           (short)aiStack_ac[iVar11 * 0xfffffff1U + 2]);
        if (bVar20) {
          aiStack_ac[iVar11 * 0xfffffff1U + 2] = iVar18;
          aiStack_ac[iVar11 * 0xfffffff1U + 1] = (int)this;
          aiStack_ac[iVar11 * -0xf] = 0x60c826;
          st::fn_004044F8(param_1,(undefined4 *)aiStack_ac[iVar11 * 0xfffffff1U + 1],
                             aiStack_ac[iVar11 * 0xfffffff1U + 2]);
          STField<undefined4>(param_1,0x209) = 0;
        }
        else {
          aiStack_ac[iVar11 * 0xfffffff1U + 2] = iVar18 * 5;
          aiStack_ac[iVar11 * 0xfffffff1U + 1] = (int)this;
          aiStack_ac[iVar11 * -0xf] = 0x60c80f;
          st::fn_004044F8(param_1,(undefined4 *)aiStack_ac[iVar11 * 0xfffffff1U + 1],
                             aiStack_ac[iVar11 * 0xfffffff1U + 2]);
          STField<int>(param_1,0x209) = STField<int>(param_1,0x209) - iVar18;
        }
      } while ((STField<int>(param_1,0x209) != 0) &&
              (local_58 = local_58 + 1, local_58 < local_74));
    }
    aiStack_ac[iVar11 * 0xfffffff1U + 2] = STField<undefined4>(param_1,0x209);
    aiStack_ac[iVar11 * 0xfffffff1U + 1] = 0x60c85c;
    st::fn_004027E8(param_1,aiStack_ac[iVar11 * 0xfffffff1U + 2]);
  }
  ExceptionList = local_14;
  return local_74;
}

// 0060CA20 FUN_0060ca20
#line 4 "decomp/ST.exe/functions/0060CA20/decomp.c"
/* [STAbiConsistencyApplier] full_eax_return target=return:-1: return=/int Evidence: all observed
   callers consume full EAX (6), none consume AL/AX, and every RET path defines full EAX; generic
   void/unsized transport requires at least two callers; sites=00497370 @ 0049752C -> read as EAX on
   every CFG path | 00497370 @ 0049756C -> read as EAX on every CFG path | 00497370 @ 00497633 ->
   read as EAX on every CFG path | 00497370 @ 00497651 -> read as EAX on every CFG path | 00497370 @
   0049765C -> read as EAX on every CFG path | 00497370 @ 00497681 -> read as EAX on every CFG path
    */

int __fastcall st::fn_0060CA20(RecoveredRecord_0060CA20_1F95243D *param_1)

{
  return param_1->field_0209;
}

// 0060CA40 FUN_0060ca40
#line 4 "decomp/ST.exe/functions/0060CA40/decomp.c"
/* [STReturnSemanticsApplier] ignored_eax_void.
   Evidence: all observed direct callers ignore the return register (ignored=2, used=0), and
   decompilation contains no value return

   [STReturnSemanticsApplier] repair_unsafe_eax_rollback.
   Evidence: restore the earlier evidence-backed void type after an unsafe automated rollback;
   post-CALL EAX reads alone do not prove a source-level return value; machine CFG audit: used=0,
   ignored=3, unknown=1 */

void __thiscall st::fn_0060CA40(void *this,int param_1)

{
  short sVar1;
  int iVar2;
  int iVar3;
  int iVar4;

  iVar4 = STField<int>(this,0x209) - param_1;
  STField<int>(this,0x209) = iVar4;
  st::fn_004027E8(this,iVar4);
  if (STField<int>(this,0x209) == 0) {
    iVar4 = STField<int>(this,0x1f9);
    STField<undefined4>(this,0x209) = 0;
    iVar4 = STBiasedDiv16(iVar4, 0xc9); /* exact signed 16-bit grid-index division */
    iVar3 = STField<int>(this,0x1ed);
    iVar3 = STBiasedDiv16(iVar3, 0xc9); /* exact signed 16-bit grid-index division */
    iVar2 = STField<int>(this,0x1e9);
    iVar2 = STBiasedDiv16(iVar2, 0xc9); /* exact signed 16-bit grid-index division */
    /* ST_CALLSITE[0060CB0F]: CALL 0x00402554; direct=00402554 DumpClassC::sub_00496E40 */
    st::fn_00402554(g_dumpClass_007FB284,iVar2,iVar3,iVar4,STField<int>(this,0x18));
  }
  return;
}

// 0060CB60 FUN_0060cb60
#line 4 "decomp/ST.exe/functions/0060CB60/decomp.c"
/* [STAbiConsistencyApplier] full_eax_return target=return:-1: return=/int Evidence: all observed
   callers consume full EAX (2), none consume AL/AX, and every RET path defines full EAX; generic
   void/unsized transport requires at least two callers; sites=00608E90 @ 0060926E -> read as EAX on
   every CFG path | 00608E90 @ 00609288 -> read as EAX on every CFG path */

int __thiscall st::fn_0060CB60(void *this,int param_1)

{
  uint *puVar1;
  puVar1 = static_cast<uint *>(st::fn_006AAC70(param_1 * 0x44));
  STField<undefined4 *>(this,0x244) = puVar1;
  *puVar1 = 0;
  if (STField<int>(this,0x244) != 0) {
    STField<int>(this,0x23c) = param_1;
    STField<undefined4>(this,0x238) = 10;
    return 1;
  }
  STField<undefined4>(this,0x238) = 10;
  return 0;
}

// 0060CBE0 FUN_0060cbe0
#line 4 "decomp/ST.exe/functions/0060CBE0/decomp.c"
undefined2 * __stdcall st::fn_0060CBE0(undefined2 *param_1,int *param_2)

{
  int iVar1;
  int iVar2;
  uint local_2c;
  int local_28;
  int local_24;
  int local_20;
  int local_1c;
  uint local_18;
  int local_14;
  int local_10;
  int local_c;
  uint local_8;
  local_2c = 0;
  iVar2 = (int)param_1 / 2;
  local_18 = 0;
  local_8 = 0;
  iVar1 = st::storage_bit_cast<int>(static_cast<uint32_t>(iVar2 + (iVar2 >> 0x1f & 7U))) >> 3;
  local_28 = STSignedDiv4(iVar2);
  local_24 = iVar2 / 2;
  local_10 = iVar1 * -2 - iVar1 / 2;
  local_20 = st::storage_bit_cast<int>(static_cast<uint32_t>(iVar2 * 3 + (iVar2 * 3 >> 0x1f & 3U))) >> 2;
  local_1c = iVar2 + -1;
  local_14 = st::storage_bit_cast<int>(static_cast<uint32_t>(iVar1 * 3 + (iVar1 * 3 >> 0x1f & 3U))) >> 2;
  local_c = local_14;
  param_1 = (undefined2 *)st::fn_006AAC70(iVar2 * 4);
  iVar1 = st::fn_00405B3C(&local_2c,st::machine_word_boundary_cast<undefined4>(&local_18),5,(int)param_1,iVar2);
  if (iVar1 == 0) {
    *param_2 = iVar2;
    return param_1;
  }
  st::fn_006AB060(&param_1);
  return nullptr;
}

// 0060CCF0 FUN_0060ccf0
#line 4 "decomp/ST.exe/functions/0060CCF0/decomp.c"
/* [STAbiConsistencyApplier] full_eax_return: return=/int Evidence: all observed callers consume
   full EAX (1), none consume AL/AX, and every RET path defines full EAX; sites=0060CEF0 @ 0060CFCF
   -> TEST TEST EAX,EAX */

int __thiscall
st::fn_0060CCF0(void *this,int param_1,int param_2,int param_3,int param_4,int param_5,int param_6,
            int param_7)

{
  uint uVar1;
  int puVar2_mg0;
  ushort *puVar2;
  int *piVar3;
  int iVar4;

  uVar1 = 0;
  if (((STField<int>(this,0x244) != 0) && (param_1 < STField<int>(this,0x23c))) &&
     (-1 < param_1)) {
    iVar4 = param_1 * 0x44;
    *(int *)(iVar4 + 0xc + STField<int>(this,0x244)) = param_5;
    *(int *)(iVar4 + 0x10 + STField<int>(this,0x244)) = param_6;
    *(int *)(iVar4 + 0x14 + STField<int>(this,0x244)) = param_7;
    *(int *)(iVar4 + 0x18 + STField<int>(this,0x244)) = param_2;
    *(int *)(iVar4 + 0x1c + STField<int>(this,0x244)) = param_3;
    *(int *)(iVar4 + 0x20 + STField<int>(this,0x244)) = param_4;
    *(int *)(iVar4 + 0x24 + STField<int>(this,0x244)) = param_5 - param_2;
    *(int *)(iVar4 + 0x28 + STField<int>(this,0x244)) = param_6 - param_3;
    *(int *)(iVar4 + 0x2c + STField<int>(this,0x244)) = param_7 - param_4;
    *(undefined4 *)(iVar4 + 0x30 + STField<int>(this,0x244)) = 0;
    *(undefined4 *)(iVar4 + 0x34 + STField<int>(this,0x244)) = 10;
    *(undefined4 *)(iVar4 + 0x38 + STField<int>(this,0x244)) = 0x14;
    /* ST_CALLSITE[0060CDE7]: CALL 0x006aadd0; direct=006AADD0 FUN_006aadd0; [STCallResultViewApplier] readability_validated; exact direct-call result=pointer:/undefined2; signature=__stdcall;pointer:/undefined2;/int;/int;/int;/int;/int;/int */
    puVar2_mg0 = (int)st::fn_006AADD0(param_2,param_3,param_4,param_5,param_6,param_7);

    puVar2 = st::fn_0040489A((undefined2 *)puVar2_mg0,
                                (int *)(iVar4 + 4 + STField<int>(this,0x244)));
    *(undefined2 **)(iVar4 + 8 + STField<int>(this,0x244)) = puVar2;
    piVar3 = st::fn_00405137(param_2,param_3,param_4,param_5,param_6,param_7,0,0,7,0x1e0);
    *(int **)(iVar4 + 0x40 + STField<int>(this,0x244)) = piVar3;
    uVar1 = st::storage_bit_cast<uint>(static_cast<uint32_t>(*(int *)(iVar4 + 8 + STField<int>(this,0x244)) != 0));
    *(uint *)(iVar4 + STField<int>(this,0x244) + 0x3c) = g_playSystem_00802A38->field_00E4;
    *(undefined4 *)(iVar4 + STField<int>(this,0x244)) = 1;
  }
  return uVar1;
}

// 0060CEF0 FUN_0060cef0
#line 4 "decomp/ST.exe/functions/0060CEF0/decomp.c"
/* [STReturnSemanticsApplier] machine_word_predicate.
   Evidence: every reachable RET is immediately dominated by an exact full-EAX definition of 0 or 1,
   and at least two resolved callers consume the machine word; machine CFG audit: used=2, ignored=0,
   unknown=0 */

int __fastcall st::fn_0060CEF0(RecoveredRecordView_0060CEF0_C00F2A90 *param_1)

{
  int iVar1;
  uint uVar2;
  uint uVar3;
  int iVar2;
  int iVar4;
  int iVar5;
  int local_10;
  int local_c;
  int local_8;

  iVar1 = param_1->field_023C;
  local_c = 0;
  local_10 = 0;
  if (0 < iVar1) {
    local_8 = 0;
    do {

      uVar2 = st::fn_006AFF50(local_8);

      uVar3 = st::fn_006AFF5B(local_8);
      iVar4 = st::storage_bit_cast<int>(static_cast<uint32_t>(param_1->field_01FD * uVar2)) / 10000 + param_1->field_01E9;
      iVar5 = st::storage_bit_cast<int>(static_cast<uint32_t>(param_1->field_01FD * uVar3)) / 10000 + param_1->field_01ED;

      iVar2 = st::fn_004040CF(param_1,local_10,iVar4,iVar5,param_1->field_01F1,
                                 st::storage_bit_cast<int>(static_cast<uint32_t>(param_1->field_01F9 * uVar2)) / 10000 + iVar4,
                                 st::storage_bit_cast<int>(static_cast<uint32_t>(param_1->field_01F9 * uVar3)) / 10000 + iVar5,
                                 param_1->field_01F1);
      if (iVar2 != 0) {
        local_c = local_c + 1;
      }
      local_8 = local_8 + (int)(0x168 / (longlong)iVar1);
      local_10 = local_10 + 1;
    } while (local_10 < param_1->field_023C);
  }
  if (local_c != param_1->field_023C) {
    return 0;
  }
  return 1;
}

// 0060D070 FUN_0060d070
#line 4 "decomp/ST.exe/functions/0060D070/decomp.c"
undefined4 __fastcall st::fn_0060D070(RecoveredRecordView_0060D070_8A22D3DD *param_1)

{
  int iVar1;
  int iVar2;
  uint uVar3;
  uint uVar4;
  int iVar5;
  int iVar6;
  short local_24 [12];
  int local_c;
  int local_8;

  local_c = 0;
  if ((param_1->field_0244 != 0) && (local_8 = 0, 0 < param_1->field_023C)) {
    do {
      iVar1 = param_1->field_0244;
      iVar5 = local_8 * 0x44;
      if (*(int *)(iVar5 + iVar1) != 0) {
        iVar6 = (g_playSystem_00802A38->field_00E4 - *(int *)(iVar5 + 0x3c + iVar1)) *
                *(int *)(iVar5 + 0x38 + iVar1);
        if (iVar6 < *(int *)(iVar5 + 4 + iVar1)) {
          if (((param_1->field_022F == '\0') && (local_8 == 0)) &&
             (uVar3 = iVar6 - STField<int>(iVar1,0x4) / 2, uVar4 = (int)uVar3 >> 0x1f,
             st::storage_bit_cast<int>(static_cast<uint32_t>((uVar3 ^ uVar4) - uVar4)) < STField<int>(iVar1,0x38))) {

            st::fn_004038E6(param_1);
            param_1->field_022F = 1;
          }
          local_c = local_c + 1;
          iVar1 = iVar5 + param_1->field_0244;
          iVar5 = *(int *)(iVar5 + 0x34 + param_1->field_0244) + STField<int>(iVar1,0x30);
          if (0x168 < iVar5) {
            iVar5 = iVar5 + -0x168;
          }
          iVar2 = STField<int>(iVar1,0x4);

          st::fn_00402333(*(RecoveredRecordView_0062CAC0_558776B8 **)(iVar1 + 0x40),
                             (STField<int>(iVar1,0x24) * iVar6) / iVar2 + STField<int>(iVar1,0x18),
                             (STField<int>(iVar1,0x28) * iVar6) / iVar2 + STField<int>(iVar1,0x1C),
                             (STField<int>(iVar1,0x2C) * iVar6) / iVar2 + STField<int>(iVar1,0x20),iVar5
                             ,STField<int>(iVar1,0x8),iVar6,local_24);
        }
        else {
          st::fn_00404F57(reinterpret_cast<RecoveredRecordView_0060D220_EC588C54 *>(param_1));
          *(undefined4 *)(iVar5 + param_1->field_0244) = 0;
        }
      }
      local_8 = local_8 + 1;
    } while (local_8 < param_1->field_023C);
    if (local_c != 0) {
      return 1;
    }
  }
  return 2;
}

// 0060D220 FUN_0060d220
#line 4 "decomp/ST.exe/functions/0060D220/decomp.c"
/* [STReturnSemanticsApplier] ignored_eax_void.
   Evidence: all observed direct callers ignore the return register (ignored=3, used=0), and
   decompilation contains no value return
   [STAbiConsistencyApplier] machine_parameter_pointer_role target=parameter:0: parameter=/void *32
   Evidence: generic machine-word parameter reaches only unscaled address bases: direct_reads=1,
   pointer_dereferences=3, scalar_uses=0; sites=0060D224 dereference: MOV EAX,dword ptr [ESI +
   0x240] | 0060D236 dereference: MOV EAX,dword ptr [ESI + 0x244] | 0060D255 dereference: MOV
   EAX,dword ptr [ESI + 0x244] */

void __fastcall st::fn_0060D220(RecoveredRecordView_0060D220_EC588C54 *param_1)

{
  int iVar1;
  int *piVar2;
  int iVar3;
  int iVar4;

  if (param_1->field_0240 == 0) {
    iVar3 = 0;
    if (0 < param_1->field_023C) {
      iVar4 = 0;
      do {
        iVar1 = param_1->field_0244 + iVar4;
        if (*(int *)(param_1->field_0244 + iVar4) != 0) {
          if (STField<int>(iVar1,0x40) != 0) {
            st::fn_00405B5A((int *)(iVar1 + 0x40));
          }
          if (*(int *)(param_1->field_0244 + 8 + iVar4) != 0) {
            st::fn_006AB060((void *)(param_1->field_0244 + 8 + iVar4));
          }
          *(undefined4 *)(param_1->field_0244 + iVar4) = 0;
        }
        iVar3 = iVar3 + 1;
        iVar4 = iVar4 + 0x44;
      } while (iVar3 < param_1->field_023C);
    }
  }
  else if ((param_1->field_0240 == 1) && (piVar2 = (int *)param_1->field_0244, *piVar2 != 0)) {
    if (piVar2[2] != 0) {
      st::fn_006AB060(piVar2 + 2);
    }
    *STField<undefined4 *>(param_1,0x244) = 0;
    return;
  }
  return;
}

// 0060D300 FUN_0060d300
#line 4 "decomp/ST.exe/functions/0060D300/decomp.c"
/* [STReturnSemanticsApplier] ignored_eax_void.
   Evidence: all observed direct callers ignore the return register (ignored=2, used=0), and
   decompilation contains no value return */

void __fastcall st::fn_0060D300(RecoveredRecordView_0060D220_EC588C54 *param_1)

{
  if (param_1->field_0244 != 0) {
    st::fn_00404F57(param_1);
    st::fn_006AB060(&param_1->field_0244);
    param_1->field_023C = 0;
  }
  return;
}

// 0060D340 FUN_0060d340
#line 4 "decomp/ST.exe/functions/0060D340/decomp.c"
undefined4 __fastcall st::fn_0060D340(RecoveredRecordView_0060D340_06E635D9 *param_1)

{
  uint uVar1;
  uVar1 = 0;
  if (((param_1->field_0244 != 0) && (param_1->field_020D == 5)) && (param_1->field_0248 == 1)) {
    uVar1 = 1;
    param_1->field_0250 = g_playSystem_00802A38->field_00E4;
  }
  return uVar1;
}

// 0060D390 FUN_0060d390
#line 4 "decomp/ST.exe/functions/0060D390/decomp.c"
/* WARNING: Function: __alloca_probe replaced with injection: alloca_probe */
/* WARNING: Unable to track spacebase fully for stack */

void __thiscall st::fn_0060D390(void *this,uint *param_1)

{
  alignas(4) byte st_stack_frame[116];

  uint uVar1;
  int iVar2;
  uint *puVar3;
  int iVar4;
  int *piVar5;
  int *piVar6;
  int iVar7;
  uint uVar8;
  int *piVar9;
  int *piVar10;
  uint *puVar11;
  int iVar12;
  uint *puVar13;
  uint auStack_70 [2];
  int local_58;
  undefined4 *local_3c;
  int *local_38;
  int local_34;
  uint local_30;
  void *local_14;
  byte *puStack_10;
  undefined *puStack_c;
  uint local_8;
  puStack_c = (undefined *)&DAT_0079cd78;
  puStack_10 = (byte *)&st_image_0072D964;
  local_14 = ExceptionList;
  local_30 = 0;
  local_3c = nullptr;
  if ((STField<int>(this,0x240) == 0) && (STField<int>(this,0x244) != 0)) {
    iVar4 = STField<int>(this,0x23c);
    auStack_70[1] = 0x60d3f2;
    piVar9 = reinterpret_cast<int *>(((st_stack_frame + 8) + iVar4 * -4));
    puVar3 = reinterpret_cast<uint *>(((st_stack_frame + 8) + iVar4 * -4));
    local_8 = 0xffffffff;
    uVar8 = iVar4 * 0x44;
    auStack_70[1 - iVar4] = 0x60d413;
    ExceptionList = &local_14;

    uVar1 = st::fn_00403413();
    iVar12 = 0;
    local_30 = uVar8;
    if (0 < STField<int>(this,0x23c)) {
      iVar7 = 0;
      do {
        *puVar3 = 0;
        if (*(int *)(iVar7 + 0x40 + STField<int>(this,0x244)) != 0) {
          uVar8 = uVar8 + uVar1;
          *puVar3 = uVar1;
          local_30 = uVar8;
        }
        iVar2 = STField<int>(this,0x244) + iVar7;
        if (STField<int>(iVar2,0x8) != 0) {
          *puVar3 = *puVar3 + STField<int>(iVar2,0x4) * 4;
          uVar8 = uVar8 + *(int *)(iVar7 + 4 + STField<int>(this,0x244)) * 4;
          local_30 = uVar8;
        }
        if (*puVar3 != 0) {
          *puVar3 = *puVar3 + 4;
          uVar8 = uVar8 + 4;
          local_30 = uVar8;
        }
        iVar12 = iVar12 + 1;
        iVar7 = iVar7 + 0x44;
        puVar3 = puVar3 + 1;
      } while (iVar12 < STField<int>(this,0x23c));
    }
    if (uVar8 != 0) {
      auStack_70[1 - iVar4] = local_30;
      auStack_70[-iVar4] = 0x60d49c;

      local_3c = (undefined4 *)st::fn_006AAC70(auStack_70[1 - iVar4]);
      if (local_3c != nullptr) {
        puVar11 = STField<undefined4 *>(this,0x244);
        puVar13 = local_3c;
        for (uVar8 = STField<int>(this,0x23c) * 0x11 & 0x3fffffff; uVar8 != 0; uVar8 = uVar8 - 1)
        {
          *puVar13 = *puVar11;
          puVar11 = puVar11 + 1;
          puVar13 = puVar13 + 1;
        }
        for (iVar4 = 0; iVar4 != 0; iVar4 = iVar4 + -1) {
          *(undefined1 *)puVar13 = *(undefined1 *)puVar11;
          puVar11 = (undefined4 *)((int)puVar11 + 1);
          puVar13 = (undefined4 *)((int)puVar13 + 1);
        }
        piVar6 = reinterpret_cast<int *>(local_3c + STField<int>(this,0x23c) * 0x11);
        local_34 = 0;
        if (0 < STField<int>(this,0x23c)) {
          local_58 = 0;
          local_38 = piVar6;
          do {
            if (*piVar9 != 0) {
              *piVar6 = *piVar9;
              /* ST_PSEUDO[raw_pointer_offset]: candidate structure field after proof; otherwise retain buffer arithmetic */
              piVar10 = *(int **)(local_58 + 0x40 + STField<int>(this,0x244));
              piVar5 = piVar6;
              if (piVar10 != nullptr) {
                piVar5 = piVar6 + 1;
                memmove(piVar5, piVar10, uVar1); /* compiler REP MOVS byte copy */
                uVar8 = 0;
                iVar4 = STField<int>(this,0x244) + local_58;
                puVar11 = *(undefined4 **)(iVar4 + 8);
                piVar5 = local_38;
                if (puVar11 != nullptr) {
                  puVar13 = (undefined4 *)((int)(piVar6 + 1) + uVar1);
                  for (uVar8 = STField<uint>(iVar4,0x4) & 0x3fffffff; uVar8 != 0; uVar8 = uVar8 - 1) {
                    *puVar13 = *puVar11;
                    puVar11 = puVar11 + 1;
                    puVar13 = puVar13 + 1;
                  }
                  for (iVar4 = 0; iVar4 != 0; iVar4 = iVar4 + -1) {
                    *(undefined1 *)puVar13 = *(undefined1 *)puVar11;
                    puVar11 = (undefined4 *)((int)puVar11 + 1);
                    puVar13 = (undefined4 *)((int)puVar13 + 1);
                  }
                }
              }
              piVar6 = (int *)((int)piVar5 + *piVar9);
              local_38 = piVar6;
            }
            local_34 = local_34 + 1;
            local_58 = local_58 + 0x44;
            piVar9 = piVar9 + 1;
          } while (local_34 < STField<int>(this,0x23c));
        }
      }
    }
  }
  *param_1 = -(uint)(local_3c != nullptr) & local_30;
  ExceptionList = local_14;
  return;
}

// 0060D810 FUN_0060d810
#line 4 "decomp/ST.exe/functions/0060D810/decomp.c"
void __thiscall st::fn_0060D810(void *this,undefined4 param_1,undefined4 param_2)

{
  void *pvVar1;
  int iVar2;
  byte *puVar3;
  byte *puVar4;

  if (STField<undefined4 *>(this,0x244) != nullptr) {
    memset(STField<undefined4 *>(this,0x244), 0, 0x2c); /* compiler bulk-zero initialization */
    iVar2 = 0;
    *STField<undefined4 *>(this,0x244) = 0;
    *(undefined4 *)(STField<int>(this,0x244) + 4) = 0x33;

    pvVar1 = st::fn_006AAC70(0xcc);
    *(void **)(STField<int>(this,0x244) + 8) = pvVar1;
    puVar3 = reinterpret_cast<byte *>((&DAT_007cf730));
    puVar4 = reinterpret_cast<byte *>((*(undefined4 **)(STField<int>(this,0x244) + 8)));
    memmove(puVar4, puVar3, 0xcc); /* compiler REP MOVS byte copy */
    *(undefined4 *)(STField<int>(this,0x244) + 0xc) = param_1;
    *(undefined4 *)(STField<int>(this,0x244) + 0x10) = param_2;
    *(undefined4 *)(STField<int>(this,0x244) + 0x14) = STField<undefined4>(this,0x1fd);
    *(undefined4 *)(STField<int>(this,0x244) + 0x18) = 0x1e;
    *(undefined4 *)(STField<int>(this,0x244) + 0x1c) = 0x7d;
    *(uint *)(STField<int>(this,0x244) + 0x28) = g_playSystem_00802A38->field_00E4;
    *STField<undefined4 *>(this,0x244) = 1;
    *(undefined4 *)(STField<int>(this,0x244) + 0x24) = 0x14;
    *(undefined4 *)(STField<int>(this,0x244) + 0x20) = 0;
    STField<undefined4>(this,0x240) = 1;
  }
  return;
}

// 0060D940 FUN_0060d940
#line 4 "decomp/ST.exe/functions/0060D940/decomp.c"
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4 __fastcall st::fn_0060D940(RecoveredRecordView_0060D940_344D28E6 *param_1)

{
  int iVar1;
  uint uVar2;
  float fVar3;
  int iVar4;
  AnonNested_AnonShape_0060D940_4FDF4902_0244_00248A15 *pAVar5;
  uint *puVar6;
  uint uVar7;
  int iVar8;
  float10 fVar9;
  /* ST_PSEUDO[call_clobber_piece]: candidate volatile-register merge after CALL: split the partial-register lifetime */
  unkbyte10 extraout_ST1;
  /* ST_PSEUDO[call_clobber_piece]: candidate volatile-register merge after CALL: split the partial-register lifetime */
  float10 extraout_ST1_00;
  longlong lVar10;
  int local_c;
  int local_8;

  fVar9 = (float10)_DAT_0079034c;
  pAVar5 = param_1->field_0244;
  if (pAVar5 == nullptr) {
    return 0;
  }
  local_8 = 0;
  fVar3 = _DAT_0079c5a4 / (float)(int)pAVar5->field_000C;
  if (0 < (int)pAVar5->field_000C) {
    do {
      fcos(fVar9 + (float10)fVar3);
      iVar1 = pAVar5->field_0010;
      uVar7 = iVar1 * local_8;
      lVar10 = st::fn_0072E288();
      /* ST_PSEUDO[call_clobber_piece]: candidate volatile-register merge after CALL: split the partial-register lifetime */
      fsin(extraout_ST1);
      iVar8 = (int)lVar10 + param_1->field_01E9;
      lVar10 = st::fn_0072E288();
      iVar4 = (int)lVar10 + param_1->field_01ED;
      local_c = 0;
      if (0 < iVar1) {
        do {
          iVar1 = param_1->field_0234;
          if ((uVar7 < STField<uint>(iVar1,0xC)) &&
             (puVar6 = (undefined4 *)(STField<int>(iVar1,0x8) * uVar7 + STField<int>(iVar1,0x1C)),
             puVar6 != nullptr)) {
            puVar6[6] = iVar8;
            puVar6[7] = iVar4;
            uVar2 = param_1->field_01F1;
            puVar6[3] = iVar8;
            /* ST_PSEUDO[call_clobber_piece]: candidate volatile-register merge after CALL: split the partial-register lifetime */
            puVar6[0xb] = (float)extraout_ST1_00;
            puVar6[8] = uVar2;
            puVar6[4] = iVar4;
            puVar6[5] = uVar2;
            puVar6[10] = 0x14;
            puVar6[9] = 0;
            *puVar6 = param_1->field_0211;
          }
          local_c = local_c + 1;
          uVar7 = uVar7 + 1;
        } while (local_c < (int)param_1->field_0244->field_0010);
      }
      pAVar5 = param_1->field_0244;
      local_8 = local_8 + 1;
      /* ST_PSEUDO[call_clobber_piece]: candidate volatile-register merge after CALL: split the partial-register lifetime */
      fVar9 = extraout_ST1_00;
    } while (local_8 < (int)pAVar5->field_000C);
  }
  return 1;
}

// 0060DAB0 FUN_0060dab0
#line 4 "decomp/ST.exe/functions/0060DAB0/decomp.c"
undefined4 __fastcall st::fn_0060DAB0(RecoveredRecordView_0060DAB0_E9F1DDF5 *param_1)

{
  short *psVar1;
  short sVar2;
  short sVar3;
  int iVar4;
  int iVar5;
  uint uVar6;
  int iVar7;
  AnonNested_AnonShape_0060DAB0_7A3B9916_0244_2655E818 *pAVar8;
  int iVar9;
  uint uVar10;
  int iVar11;
  longlong lVar12;
  int local_18;
  int local_14;
  int local_10;
  int local_c;

  pAVar8 = param_1->field_0244;
  uVar6 = 2;
  if ((pAVar8 != nullptr) &&
     (param_1->field_0240 == 1)) {
    iVar7 = g_playSystem_00802A38->field_00E4 - *(int *)(pAVar8 + 1);
    pAVar8->field_001C = pAVar8->field_001C + 6;
    iVar9 = param_1->field_0244->field_0018 * iVar7;
    param_1->field_0244->field_0014 = param_1->field_01FD + iVar9;
    pAVar8 = param_1->field_0244;
    if (iVar9 < (int)pAVar8->field_001C) {
      local_14 = (pAVar8->field_0010 * iVar9) / (int)pAVar8->field_001C;
    }
    else {
      local_14 = pAVar8->field_0010;
    }
    pAVar8->field_0020 = pAVar8->field_0020 + 1;
    pAVar8 = param_1->field_0244;
    if ((int)pAVar8->field_0020 <= (int)pAVar8->field_0024) {
      pAVar8->field_0020 = 0;
    }
    pAVar8 = param_1->field_0244;
    local_18 = 0;
    if (0 < (int)pAVar8->field_000C) {
      do {
        iVar9 = pAVar8->field_0010;
        local_c = 0;
        if (0 < local_14) {
          local_10 = 0;
          do {
            iVar11 = param_1->field_0234;
            uVar10 = local_c + iVar9 * local_18;
            if ((uVar10 < STField<uint>(iVar11,0xC)) &&
               (iVar11 = STField<int>(iVar11,0x8) * uVar10 + STField<int>(iVar11,0x1C), iVar11 != 0)) {
              pAVar8 = param_1->field_0244;
              iVar4 = pAVar8->field_0014;
              psVar1 = (short *)(pAVar8->field_0008 + (local_10 / (int)pAVar8->field_0010) * 4);
              iVar5 = pAVar8->field_001C;
              sVar2 = *psVar1;
              fcos((float10)STField<float>(iVar11,0x2C));
              sVar3 = psVar1[1];
              lVar12 = st::fn_0072E288();
              fsin((float10)STField<float>(iVar11,0x2C));
              STField<int>(iVar11,0xC) = (int)lVar12 + STField<int>(iVar11,0x18);
              lVar12 = st::fn_0072E288();
              STField<int>(iVar11,0x10) = (int)lVar12 + STField<int>(iVar11,0x1C);
              STField<int>(iVar11,0x14) = STField<int>(iVar11,0x20) + (int)sVar3 / (iVar7 * 0x50 + 200);
              if (iVar4 - (iVar5 * sVar2) / 10000 < param_1->field_01F9) {
                if ((STField<int>(iVar11,0x4) == 0) && (-1 < (int)STField<uint>(iVar11,0x3C))) {
                  STField<int>(iVar11,0x24) = param_1->field_0244->field_0020 + local_c;

                  st::fn_006EAAA0
                            (g_sT3DSMAPContext_00807598,STField<uint>(iVar11,0x3C),0);
                  STField<undefined4>(iVar11,0x4) = 1;
                }
                if (STField<int>(iVar11,0x28) < STField<int>(iVar11,0x24)) {
                  STField<int>(iVar11,0x24) = STField<int>(iVar11,0x24) % STField<int>(iVar11,0x28);
                }
              }
              else if ((STField<int>(iVar11,0x4) != 0) && (-1 < (int)STField<uint>(iVar11,0x3C))) {
                st::fn_006EAB60
                          (g_sT3DSMAPContext_00807598,STField<uint>(iVar11,0x3C));
                STField<undefined4>(iVar11,0x4) = 0xffffffff;
              }
            }
            local_c = local_c + 1;
            local_10 = local_10 + 0x33;
          } while (local_c < local_14);
        }
        pAVar8 = param_1->field_0244;
        local_18 = local_18 + 1;
      } while (local_18 < (int)pAVar8->field_000C);
    }
    uVar6 = 1;
  }
  return uVar6;
}

// 0060DD70 FUN_0060dd70
#line 4 "decomp/ST.exe/functions/0060DD70/decomp.c"
int __fastcall st::fn_0060DD70(RecoveredRecordView_0060DD70_6BD00D59 *param_1)

{
  short sVar1;
  VisibleClassTy *pVVar2;
  VisibleClassTy *pVVar3;
  int iVar4;
  int iVar5;
  int iVar6;
  int local_24;
  int local_20;
  int local_1c;
  int local_18;
  int local_14;
  int local_10;
  int local_c;
  int local_8;

  iVar5 = param_1->field_01E9;
  iVar5 = STBiasedDiv16(iVar5, 0xc9); /* exact signed 16-bit grid-index division */
  iVar6 = param_1->field_01ED;
  iVar6 = STBiasedDiv16(iVar6, 0xc9); /* exact signed 16-bit grid-index division */
  iVar4 = param_1->field_01F1;
  local_8 = STBiasedDiv16(iVar4, 200); /* exact signed 16-bit grid-index division */
  iVar4 = param_1->field_024C;
  if ((((g_sT3DSMAPContext_00807598->field_0048 <= iVar4 + iVar5) &&
       (iVar5 - iVar4 <= g_sT3DSMAPContext_00807598->field_0058)) &&
      (g_sT3DSMAPContext_00807598->field_0044 <= iVar4 + iVar6)) &&
     (iVar6 - iVar4 <= g_sT3DSMAPContext_00807598->field_0054)) {

    local_14 = st::fn_006DDBD0();
    pVVar2 = g_visibleClass_00802A88;
    if (local_14 == 0) {
      return 0;
    }
    if (g_visibleClass_00802A88 == nullptr) {
      return local_14;
    }
    iVar4 = param_1->field_024C;
    local_18 = iVar6 - iVar4;
    if (local_18 < 0) {
      local_18 = 0;
    }
    local_c = iVar5 - iVar4;
    if (local_c < 0) {
      local_c = 0;
    }
    local_1c = iVar4 + 1 + iVar6;
    if (g_worldGrid.sizeY < local_1c) {
      local_1c = (int)g_worldGrid.sizeY;
    }
    local_10 = iVar4 + 1 + iVar5;
    if (g_worldGrid.sizeX < local_10) {
      local_10 = (int)g_worldGrid.sizeX;
    }
    if (DAT_0080874d == -1) {
      return local_14;
    }
    if (g_visibleClass_00802A88->field_00F8 == 0) {
      return local_14;
    }
    /* ST_CALLSITE[0060DEE8]: CALL 0x00403f53; direct=00403F53 VisibleClassTy::sub_00558C00 */
    st::fn_00403F53
              (g_visibleClass_00802A88,g_visibleClass_00802A88->field_010C,iVar5,iVar6,&local_20,
               &local_24);
    iVar6 = local_8;
    iVar5 = local_18;
    pVVar3 = g_visibleClass_00802A88;
    if (local_8 < 0) {
      return local_14;
    }
    if (4 < local_8) {
      return local_14;
    }
    if (local_20 < 0) {
      return local_14;
    }
    if (pVVar2->field_0030 <= local_20) {
      return local_14;
    }
    iVar4 = g_centeredOffsets5[local_8] + local_24;
    if (iVar4 < 0) {
      return local_14;
    }
    if (pVVar2->field_0034 <= iVar4) {
      return local_14;
    }
    if (pVVar2->field_004C == nullptr) {
      return local_14;
    }
    if (pVVar2->field_004C[local_20 + iVar4 * pVVar2->field_0030] != 0) {
      return local_14;
    }
    if (DAT_0080874d == -1) {
      return local_14;
    }
    if (g_visibleClass_00802A88->field_00F8 == 0) {
      return local_14;
    }
    /* ST_CALLSITE[0060DF8D]: CALL 0x00403f53; direct=00403F53 VisibleClassTy::sub_00558C00 */
    st::fn_00403F53
              (g_visibleClass_00802A88,g_visibleClass_00802A88->field_010C,local_c,local_18,
               &local_24,&local_20);
    pVVar2 = g_visibleClass_00802A88;
    if (local_24 < 0) {
      return local_14;
    }
    if (pVVar3->field_0030 <= local_24) {
      return local_14;
    }
    iVar6 = g_centeredOffsets5[iVar6] + local_20;
    if (iVar6 < 0) {
      return local_14;
    }
    if (pVVar3->field_0034 <= iVar6) {
      return local_14;
    }
    if (pVVar3->field_004C == nullptr) {
      return local_14;
    }
    if (pVVar3->field_004C[local_24 + iVar6 * pVVar3->field_0030] != 0) {
      return local_14;
    }
    if (DAT_0080874d == -1) {
      return local_14;
    }
    if (g_visibleClass_00802A88->field_00F8 == 0) {
      return local_14;
    }
    /* ST_CALLSITE[0060E01B]: CALL 0x00403f53; direct=00403F53 VisibleClassTy::sub_00558C00 */
    st::fn_00403F53
              (g_visibleClass_00802A88,g_visibleClass_00802A88->field_010C,local_10,iVar5,&local_24,
               &local_20);
    iVar6 = local_8;
    iVar5 = local_1c;
    pVVar3 = g_visibleClass_00802A88;
    if (local_24 < 0) {
      return local_14;
    }
    if (pVVar2->field_0030 <= local_24) {
      return local_14;
    }
    iVar4 = g_centeredOffsets5[local_8] + local_20;
    if (iVar4 < 0) {
      return local_14;
    }
    if (pVVar2->field_0034 <= iVar4) {
      return local_14;
    }
    if (pVVar2->field_004C == nullptr) {
      return local_14;
    }
    if (pVVar2->field_004C[local_24 + iVar4 * pVVar2->field_0030] != 0) {
      return local_14;
    }
    if (DAT_0080874d == -1) {
      return local_14;
    }
    if (g_visibleClass_00802A88->field_00F8 == 0) {
      return local_14;
    }
    /* ST_CALLSITE[0060E0AB]: CALL 0x00403f53; direct=00403F53 VisibleClassTy::sub_00558C00 */
    st::fn_00403F53
              (g_visibleClass_00802A88,g_visibleClass_00802A88->field_010C,local_c,local_1c,
               &local_24,&local_20);
    if (local_24 < 0) {
      return local_14;
    }
    if (pVVar3->field_0030 <= local_24) {
      return local_14;
    }
    local_20 = g_centeredOffsets5[iVar6] + local_20;
    if (local_20 < 0) {
      return local_14;
    }
    if (pVVar3->field_0034 <= local_20) {
      return local_14;
    }
    if (pVVar3->field_004C == nullptr) {
      return local_14;
    }
    if (pVVar3->field_004C[local_24 + local_20 * pVVar3->field_0030] != 0) {
      return local_14;
    }
    /* ST_CALLSITE[0060E0F9]: CALL 0x00404e5d; direct=00404E5D VisibleClassTy::sub_005F1D80 */
    iVar5 = st::fn_00404E5D(g_visibleClass_00802A88,local_10,iVar5,local_8);
    if (iVar5 == 1) {
      return local_14;
    }
  }
  return 0;
}

// 0060E210 FUN_0060e210
#line 4 "decomp/ST.exe/functions/0060E210/decomp.c"
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* [STPrototypeApplier] Propagated parameter 3.
   Evidence: 0060CBE0 -> 0060E210 @ 0060CC81 | 00614C80 -> 0060E210 @ 00614DB0 | 00615430 ->
   0060E210 @ 006156C1

   [STPrototypeApplier] Propagated parameter 0.
   Evidence: 0060E2EC FILD dword ptr [EAX + ESI*0x4] classifies dword parameter loaded at 0060E2DF |
   0060E35B FILD dword ptr [EDX] classifies dword parameter loaded at 0060E34F

   [STReturnSemanticsApplier] machine_scalar_return.
   Evidence: every reachable RET carries a machine-proven scalar domain; exact negative immediate
   returns establish signed int while zero is a signedness-neutral member of that same domain;
   machine CFG audit: used=4, ignored=0, unknown=0 */

int __stdcall st::fn_0060E210(void *param_1,undefined4 param_2,int param_3,int param_4,int param_5)

{
  int iVar1;
  double *pdVar2;
  int iVar3;
  int iVar4;
  double *pdVar5;
  int iVar6;
  float10 fVar7;
  /* ST_PSEUDO[call_clobber_piece]: candidate volatile-register merge after CALL: split the partial-register lifetime */
  float10 extraout_ST1;
  longlong lVar8;

  iVar1 = param_3;
  pdVar2 = static_cast<double *>(st::fn_006AAC70(param_3 * 8));
  if (pdVar2 != nullptr) {
    iVar6 = param_3 + -1;
    *(undefined4 *)pdVar2 = 0;
    STField<undefined4>(pdVar2,4) = 0x3ff00000;
    *(undefined4 *)(pdVar2 + iVar6) = 0;
    *(undefined4 *)((int)pdVar2 + iVar6 * 8 + 4) = 0x3ff00000;
    iVar4 = param_3 + -3;
    fVar7 = (float10)_DAT_0079cd88 / (float10)(param_5 + -1);
    iVar3 = 0;
    pdVar5 = pdVar2;
    int param_3_after_write = iVar6; /* compiler stack-slot lifetime split */
    if (-1 < iVar4) {
      do {
        iVar3 = iVar3 + 1;
        pdVar5[1] = ((double)param_3_after_write * *pdVar5) / (double)iVar3;
        pdVar5 = pdVar5 + 1;
        param_3_after_write = param_3_after_write + -1;
      } while (iVar3 <= iVar4);
    }
    param_3_after_write = 0;
    if (0 < param_5) {
      do {
        if ((float10)_DAT_007901c0 < (float10)param_3_after_write * fVar7) {
          if (1 < iVar6) {
            iVar4 = iVar1 + -2;
            do {
              iVar4 = iVar4 + -1;
            } while (iVar4 != 0);
          }
          iVar4 = iVar6;
          if (0 < iVar6) {
            do {
              iVar4 = iVar4 + -1;
            } while (iVar4 != 0);
          }
        }
        else {
          if (1 < iVar6) {
            iVar4 = iVar1 + -2;
            do {
              iVar4 = iVar4 + -1;
            } while (iVar4 != 0);
          }
          if (-1 < iVar1 + -2) {
            iVar4 = iVar1 + -1;
            do {
              iVar4 = iVar4 + -1;
            } while (iVar4 != 0);
          }
        }
        lVar8 = st::fn_0072E288();
        *(short *)param_4 = (short)lVar8;
        lVar8 = st::fn_0072E288();
        *(short *)(param_4 + 2) = (short)lVar8;
        param_4 = param_4 + 4;
        param_3_after_write = param_3_after_write + 1;
        /* ST_PSEUDO[call_clobber_piece]: candidate volatile-register merge after CALL: split the partial-register lifetime */
        fVar7 = extraout_ST1;
      } while (param_3_after_write < param_5);
    }
    st::fn_006A5E90(reinterpret_cast<short *>(pdVar2));
    return 0;
  }
  return -2;
}

// 0060E470 FUN_0060e470
#line 4 "decomp/ST.exe/functions/0060E470/decomp.c"
undefined4 __cdecl
st::fn_0060E470(int param_1,int param_2,int param_3,int param_4,int param_5,int param_6,int param_7,
            int param_8,undefined4 param_9,int *param_10,int *param_11,int *param_12)

{
  int iVar1;
  int iVar2;
  int iVar3;
  int iVar4;
  int iVar5;
  int local_8;

  iVar1 = param_4;
  if (0x22a748 <
      (param_8 - param_5) * (param_8 - param_5) + (param_7 - param_4) * (param_7 - param_4)) {
    *param_10 = param_4;
    *param_11 = param_5;
    *param_12 = param_6;
    return 0;
  }
  if (0x22a749 <
      (param_8 - param_2) * (param_8 - param_2) + (param_7 - param_1) * (param_7 - param_1)) {
    iVar4 = (param_4 - param_1) / 2 + param_1;
    iVar5 = (param_5 - param_2) / 2 + param_2;
    iVar3 = (param_6 - param_3) / 2 + param_3;
    local_8 = param_3;
    /* ST_PSEUDO[stack_slot_reuse]: compiler reused a dead incoming argument slot; split the post-write lifetime into a local variable */
    param_4 = 3;
    /* ST_PSEUDO[stack_slot_reuse]: compiler reused a dead incoming argument slot; split the post-write lifetime into a local variable */
    param_3 = iVar1;
    do {
      iVar1 = iVar4;
      iVar2 = iVar5;
      if (0x22a749 < (iVar5 - param_8) * (iVar5 - param_8) + (iVar4 - param_7) * (iVar4 - param_7))
      {
        iVar1 = param_1;
        iVar2 = param_2;
        param_3 = iVar4;
        /* ST_PSEUDO[stack_slot_reuse]: compiler reused a dead incoming argument slot; split the post-write lifetime into a local variable */
        param_5 = iVar5;
        /* ST_PSEUDO[stack_slot_reuse]: compiler reused a dead incoming argument slot; split the post-write lifetime into a local variable */
        param_6 = iVar3;
        iVar3 = local_8;
      }
      local_8 = iVar3;
      /* ST_PSEUDO[stack_slot_reuse]: compiler reused a dead incoming argument slot; split the post-write lifetime into a local variable */
      param_2 = iVar2;
      /* ST_PSEUDO[stack_slot_reuse]: compiler reused a dead incoming argument slot; split the post-write lifetime into a local variable */
      param_1 = iVar1;
      iVar4 = (param_1 - param_3) / 2 + param_3;
      iVar5 = (param_2 - param_5) / 2 + param_5;
      iVar3 = (local_8 - param_6) / 2 + param_6;
      param_4 = param_4 + -1;
    } while (param_4 != 0);
    *param_10 = iVar4;
    *param_11 = iVar5;
    *param_12 = iVar3;
    return 1;
  }
  *param_10 = (st::storage_bit_cast<int>(static_cast<uint32_t>((param_4 - param_1) + (param_4 - param_1 >> 0x1f & 7U))) >> 3) + param_1;
  *param_11 = (st::storage_bit_cast<int>(static_cast<uint32_t>((param_5 - param_2) + (param_5 - param_2 >> 0x1f & 7U))) >> 3) + param_2;
  *param_12 = (st::storage_bit_cast<int>(static_cast<uint32_t>((param_6 - param_3) + (param_6 - param_3 >> 0x1f & 7U))) >> 3) + param_3;
  return 1;
}

// 0060E680 FUN_0060e680
#line 4 "decomp/ST.exe/functions/0060E680/decomp.c"
/* [STAbiConsistencyApplier] machine_parameter_pointer_role target=parameter:7: parameter=/void *32
   Evidence: generic machine-word parameter reaches only unscaled address bases: direct_reads=3,
   pointer_dereferences=3, scalar_uses=0; sites=0060E6EA dereference: CMP ECX,dword ptr [EAX + 0xc]
   | 0060E7C3 dereference: CMP ECX,dword ptr [EAX + 0xc] | 0060E8CA dereference: CMP EDX,dword ptr
   [EAX + 0xc] */

undefined4 __cdecl
st::fn_0060E680(uint param_1,uint param_2,uint param_3,uint param_4,uint param_5,uint param_6,
            int *param_7,RecoveredRecord_0060E680_206C65A9 *param_8,uint *param_9,uint *param_10,
            uint *param_11)

{
  int iVar1;
  int iVar2;
  int iVar3;
  uint uVar4;
  int iVar5;
  uint uVar6;
  uint uVar7;
  uint uVar8;
  uint local_10;
  uint local_c;
  uint local_8;

  uVar6 = param_4;
  iVar3 = *param_7;
  iVar5 = (param_4 ^ (int)param_4 >> 0x1f) - ((int)param_4 >> 0x1f);
  if ((iVar5 < iVar3) &&
     (iVar1 = (param_5 ^ (int)param_5 >> 0x1f) - ((int)param_5 >> 0x1f), iVar1 < iVar3)) {
    iVar2 = (param_6 ^ (int)param_6 >> 0x1f) - ((int)param_6 >> 0x1f);
    if ((iVar2 < param_7[2]) &&
       (param_7[2] * iVar2 * iVar2 + iVar3 * iVar5 * iVar5 + param_7[1] * iVar1 * iVar1 <
        param_8->field_000C)) {

      iVar3 = st::fn_006ACF0D(param_4,param_5,param_6,param_1,param_2,param_3);
      if (0xc9 < iVar3) {
        /* ST_PSEUDO[stack_slot_reuse]: compiler reused a dead incoming argument slot; split the post-write lifetime into a local variable */
        param_1 = st::storage_bit_cast<int>(static_cast<uint32_t>((param_1 - param_4) * 0xc9)) / iVar3 + param_4;
        /* ST_PSEUDO[stack_slot_reuse]: compiler reused a dead incoming argument slot; split the post-write lifetime into a local variable */
        param_2 = st::storage_bit_cast<int>(static_cast<uint32_t>((param_2 - param_5) * 0xc9)) / iVar3 + param_5;
        /* ST_PSEUDO[stack_slot_reuse]: compiler reused a dead incoming argument slot; split the post-write lifetime into a local variable */
        param_3 = st::storage_bit_cast<int>(static_cast<uint32_t>((param_3 - param_6) * 0xc9)) / iVar3 + param_6;
      }
      iVar3 = *param_7;
      iVar5 = (param_1 ^ (int)param_1 >> 0x1f) - ((int)param_1 >> 0x1f);
      if ((iVar5 < iVar3) &&
         (iVar1 = (param_2 ^ (int)param_2 >> 0x1f) - ((int)param_2 >> 0x1f), iVar1 < iVar3)) {
        iVar2 = (param_3 ^ (int)param_3 >> 0x1f) - ((int)param_3 >> 0x1f);
        if ((iVar2 < param_7[2]) &&
           (param_7[2] * iVar2 * iVar2 + iVar3 * iVar5 * iVar5 + param_7[1] * iVar1 * iVar1 <
            param_8->field_000C)) {
          *param_9 = (st::storage_bit_cast<int>(static_cast<uint32_t>((param_4 - param_1) + ((int)(param_4 - param_1) >> 0x1f & 7U))) >> 3) +
                     param_1;
          *param_10 = (st::storage_bit_cast<int>(static_cast<uint32_t>((param_5 - param_2) + ((int)(param_5 - param_2) >> 0x1f & 7U))) >> 3) +
                      param_2;
          *param_11 = (st::storage_bit_cast<int>(static_cast<uint32_t>((param_6 - param_3) + ((int)(param_6 - param_3) >> 0x1f & 7U))) >> 3) +
                      param_3;
          return 1;
        }
      }
      uVar8 = st::storage_bit_cast<int>(static_cast<uint32_t>(param_5 - param_2)) / 2 + param_2;
      uVar7 = st::storage_bit_cast<int>(static_cast<uint32_t>(param_4 - param_1)) / 2 + param_1;
      uVar4 = st::storage_bit_cast<int>(static_cast<uint32_t>(param_6 - param_3)) / 2 + param_3;
      local_c = param_2;
      local_10 = param_3;
      param_3 = param_4;
      param_2 = param_5;
      /* ST_PSEUDO[stack_slot_reuse]: compiler reused a dead incoming argument slot; split the post-write lifetime into a local variable */
      param_4 = 7;
      local_8 = param_1;
      do {
        iVar5 = (uVar7 ^ (int)uVar7 >> 0x1f) - ((int)uVar7 >> 0x1f);
        if ((iVar5 < iVar3) &&
           (iVar1 = (uVar8 ^ (int)uVar8 >> 0x1f) - ((int)uVar8 >> 0x1f), iVar1 < iVar3)) {
          iVar2 = (uVar4 ^ (int)uVar4 >> 0x1f) - ((int)uVar4 >> 0x1f);
          if ((iVar2 < param_7[2]) &&
             (uVar6 = param_3,
             param_7[2] * iVar2 * iVar2 + iVar3 * iVar5 * iVar5 + param_7[1] * iVar1 * iVar1 <
             param_8->field_000C)) {
            uVar6 = uVar7;
            param_2 = uVar8;
            param_3 = uVar7;
            /* ST_PSEUDO[stack_slot_reuse]: compiler reused a dead incoming argument slot; split the post-write lifetime into a local variable */
            param_6 = uVar4;
            uVar4 = local_10;
            uVar8 = local_c;
            uVar7 = local_8;
          }
        }
        local_8 = uVar7;
        local_c = uVar8;
        local_10 = uVar4;
        uVar8 = st::storage_bit_cast<int>(static_cast<uint32_t>(local_c - param_2)) / 2 + param_2;
        uVar7 = st::storage_bit_cast<int>(static_cast<uint32_t>(local_8 - uVar6)) / 2 + uVar6;
        uVar4 = st::storage_bit_cast<int>(static_cast<uint32_t>(local_10 - param_6)) / 2 + param_6;
        param_4 = param_4 - 1;
      } while (param_4 != 0);
      *param_9 = uVar7;
      *param_10 = uVar8;
      *param_11 = uVar4;
      return 1;
    }
  }
  *param_9 = param_4;
  *param_10 = param_5;
  *param_11 = param_6;
  return 0;
}

// 0060EA30 FUN_0060ea30
#line 4 "decomp/ST.exe/functions/0060EA30/decomp.c"
undefined4 __thiscall st::fn_0060EA30(void *this,RecoveredRecordView_0060EA30_C6688588 *param_1)

{
  uint uVar1;
  uint uVar2;
  int iVar3;
  int iVar4;
  byte *puVar5;
  byte *puVar6;
  byte *local_8;

  uVar1 = param_1->field_0010;
  local_8 = (byte *)this;
  if (uVar1 < 4) {
    if (uVar1 == 3) {
      st::fn_00401F9B(static_cast<RecoveredRecordView_00614BF0_6DFFCCF9 *>(this));
      return 0;
    }
    if (uVar1 == 0) {

      iVar3 = st::fn_00404525(static_cast<RecoveredReceiver_0060EF40 *>(this));
      if (iVar3 != 0) {

        st::fn_0040463D(static_cast<RecoveredRecord_0060EC00_3D989AA8 *>(this));
        STField<undefined4>(this,0x20c) = 9;
        return 0;
      }
    }
    else if (uVar1 == 2) {
      puVar5 = (byte *)param_1->field_0014;
      if (puVar5[3] != 2) {
        puVar6 = (byte *)((int)this + 0x1d5);
        memmove(puVar6, puVar5, 0x14); /* compiler REP MOVS byte copy */
        STField<undefined4>(this,0x1d5) = 0x15e;
        STField<undefined4>(this,0x24) = STField<undefined4>(this,0x1d9);
        st::fn_004042EB(this,(RecoveredRecordView_00614400_14E15A9C *)param_1->field_0014);
        st::fn_00404566(static_cast<RecoveredRecordView_00615390_7AAA2AA2 *>(this));

        uVar2 = st::fn_00405475();
        STField<char>(this,0x2e9) = (char)uVar2;
        return 0;
      }

      st::fn_00402FF9(this,reinterpret_cast<undefined4 *>(puVar5));
      memset((void *)((int)this + 0x2eb), 0, 0x2d); /* compiler bulk-zero initialization */
      iVar4 = 0;
      if (((STField<int>(this,0x20c) != 7) && (STField<int>(this,0x20c) != 9)) &&
         /* ST_CALLSITE[0060EAFB]: CALL 0x00405993; direct=00405993 STGenBombC::LoadImagSpr */
         (iVar4 = st::fn_00405993(static_cast<STGenBombC *>(this),1,0), iVar4 != 0)) {
        return 0;
      }

      st::fn_0040463D(static_cast<RecoveredRecord_0060EC00_3D989AA8 *>(this));
      STField<undefined4>(this,0x20c) = 9;
      return 0;
    }
  }
  else if ((uVar1 == 0x10f) &&
          /* ST_CALLSITE[0060EB66]: CALL 0x00402275; direct=00402275 thunk_FUN_00614950; [STCallResultViewApplier] presentation_only; exact direct-call result=pointer:/int; source view only; no Ghidra override */
          (local_8 = STPointerBoundaryCast<byte *>(st::fn_00402275(this,reinterpret_cast<int *>(&param_1))), local_8 != nullptr)) {
    /* ST_CALLSITE[0060EB81]: CALL 0x004025f9; direct=004025F9 STPlaySystemC::SaveObjData */
    st::fn_004025F9
              (g_playSystem_00802A38,STField<int *>(this,0x18),local_8,(uint)param_1);
    st::fn_006AB060(&local_8);
  }
  return 0;
}

// 0060EC00 FUN_0060ec00
#line 4 "decomp/ST.exe/functions/0060EC00/decomp.c"
/* [STPrototypeApplier] Propagated return.
   Evidence: 0060EC00 returns return of sub_006E60A0 @ 0060EC26 */

int __fastcall st::fn_0060EC00(RecoveredRecord_0060EC00_3D989AA8 *param_1)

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

// 0060EC40 FUN_0060ec40
#line 4 "decomp/ST.exe/functions/0060EC40/decomp.c"
/* [STUnclaimedCodeApplier] Exact function entry recovered from thunk_target.
   Evidence: P:007CA9AC>00404755

   [STObjectFactoryApplier] Central object factory for 0x0147 (ST_OBJECT_TYPE_0147).
   Evidence: registry[81] at 007CA9A8 stores type 0x0147 and executable pointer 00404755; allocation
   size 792 has no unique current class-layout match */

void * __cdecl st::fn_0060EC40(void)

{
  uint *puVar1;
  puVar1 = st::fn_006B04D0(0x318);
  if (puVar1 != nullptr) {
    puVar1 = st::fn_00401924(puVar1);
    return puVar1;
  }
  return nullptr;
}

// 0060EC70 FUN_0060ec70
#line 4 "decomp/ST.exe/functions/0060EC70/decomp.c"
undefined4 * __fastcall st::fn_0060EC70(undefined4 *param_1)

{

  /* ST_CALLSITE[0060EC74]: CALL 0x00401933; direct=00401933 STGameObjC::STGameObjC */
  st::fn_00401933(reinterpret_cast<STGameObjC *>(param_1));
  *param_1 = st::machine_word_boundary_cast<undefined4>(&st_global_0079CD94);
  if (param_1 != nullptr) {
    memset((void *)((int)param_1 + 0x1d5), 0, 0x116); /* compiler bulk-zero initialization */
    return param_1;
  }
  memset(nullptr, 0, 0x116); /* compiler bulk-zero initialization */
  return nullptr;
}

// 0060ECC0 FUN_0060ecc0
#line 4 "decomp/ST.exe/functions/0060ECC0/decomp.c"
undefined4 __stdcall st::fn_0060ECC0(void)

{
  return 1;
}

// 0060ECE0 FUN_0060ece0
#line 4 "decomp/ST.exe/functions/0060ECE0/decomp.c"
/* [STReturnSemanticsApplier] ignored_eax_void.
   Evidence: all observed direct callers ignore the return register (ignored=2, used=0, unknown=0),
   and decompilation contains no value return */

void __thiscall
st::fn_0060ECE0(void *this,int param_1,int param_2,int param_3,int param_4,int param_5,int param_6,
            int param_7,int param_8)

{
  short *psVar1;
  int iVar2;
  int iVar3;
  short *psVar4;

  STField<int>(this,0x256) = param_8;
  STField<short>(this,0x25a) = (short)param_2;
  STField<short>(this,0x260) = (short)param_2;
  STField<short>(this,0x25e) = (short)param_4;
  STField<short>(this,0x264) = (short)param_4;
  STField<short>(this,0x25c) = (short)param_3;
  STField<short>(this,0x262) = (short)param_3;
  STField<short>(this,0x266) = (short)(param_5 % 0xc9);
  STField<short>(this,0x268) = (short)(param_6 % 0xc9);
  STField<short>(this,0x26a) = (short)(param_7 % 200);
  if (param_8 == 2) {

    iVar2 = st::fn_006ACF0D(param_2,param_3,param_4,param_5,param_6,param_7);
    STField<int>(this,0x28c) = iVar2;
    STField<int>(this,0x27c) = ((param_5 - param_2) * 10000) / iVar2;
    STField<int>(this,0x280) = ((param_6 - param_3) * 10000) / iVar2;
    STField<int>(this,0x284) = ((param_7 - param_4) * 10000) / iVar2;
  }
  else {
    STField<undefined4>(this,0x28c) = 0;
    if (((STField<int>(this,0x2dd) != 0) && (1 < STField<int>(this,0x2d5))) &&
       (param_1 < STField<int>(this,0x2d5))) {
      iVar3 = param_1 * 0x1c;
      do {
        psVar4 = (short *)(STField<int>(this,0x2dd) + iVar3);
        *psVar4 = *psVar4 * 0xc9 + STField<short>(this,0x266);
        *(short *)(STField<int>(this,0x2dd) + 2 + iVar3) =
             *(short *)(STField<int>(this,0x2dd) + 2 + iVar3) * 0xc9 +
             STField<short>(this,0x268);
        psVar4 = (short *)(STField<int>(this,0x2dd) + 4 + iVar3);
        psVar1 = (short *)(STField<int>(this,0x2dd) + 4 + iVar3);
        param_1 = param_1 + 1;
        iVar3 = iVar3 + 0x1c;
        *psVar1 = *psVar4 * 200 + STField<short>(this,0x26a);
      } while (param_1 < STField<int>(this,0x2d5));
    }
  }
  STField<undefined4>(this,0x288) = 0x21;
  STField<uint>(this,0x294) = g_playSystem_00802A38->field_00E4;
  STField<uint>(this,0x298) = g_playSystem_00802A38->field_00E4;
  return;
}

// 0060F940 FUN_0060f940
#line 1 "decomp/ST.exe/functions/0060F940/decomp.c"

/* [STAbiConsistencyApplier] full_eax_return target=return:-1: return=/int Evidence: all observed
   callers consume full EAX (3), none consume AL/AX, and every RET path defines full EAX; generic
   void/unsized transport requires at least two callers; sites=0060EF40 @ 0060F544 -> read as EAX on
   every CFG path | 0060EF40 @ 0060F604 -> read as EAX on every CFG path | 00614C80 @ 00614D06 ->
   read as EAX on every CFG path */

int __stdcall st::fn_0060F940(int param_1,int param_2,RecoveredRecordView_0060F940_8057A92D *param_3,int param_4,
                int param_5,int param_6,int param_7,int param_8,int param_9,int param_10,
                int param_11,int param_12,int param_13,int *param_14,int *param_15)

{
  short *psVar1;
  short *psVar2;
  short *psVar3;
  int iVar4;
  int iVar5;
  int local_EAX_433;
  int iVar6;
  int iVar7;
  int local_EAX_1611;
  int iVar8;
  int iVar9;
  int iVar10;
  int local_8;

  local_8 = -1;
  /* ST_PSEUDO[stack_slot_reuse]: compiler reused a dead incoming argument slot; split the post-write lifetime into a local variable */
  if (param_4 == 0) {

    iVar6 = st::fn_006ACF0D(param_5,param_6,param_7,param_8,param_9,param_10);

    iVar7 = st::fn_006ACF0D(param_8,param_9,param_10,param_11,param_12,param_13);
    if ((iVar6 != 0) && (iVar7 != 0)) {
      iVar8 = (param_13 - param_10) * (param_10 - param_7) +
              (param_12 - param_9) * (param_9 - param_6) +
              (param_11 - param_8) * (param_8 - param_5);
      if (iVar6 < iVar7) {
        iVar8 = ((iVar8 / iVar6) * 10000) / iVar7;
      }
      else {
        iVar8 = ((iVar8 / iVar7) * 10000) / iVar6;
      }
      *param_14 = iVar8;
      *param_15 = iVar7;
      param_3->field_0008 = iVar6;
      if (iVar8 != 0) {
        iVar8 = (iVar6 * 10000) / iVar8;
        param_3->field_000C = (param_8 - param_5) * 10 - ((param_11 - param_8) * iVar8 * 10) / iVar7
        ;
        param_3->field_0010 = (param_9 - param_6) * 10 - ((param_12 - param_9) * iVar8 * 10) / iVar7
        ;
        param_3->field_0014 =
             (param_10 - param_7) * 10 - ((param_13 - param_10) * iVar8 * 10) / iVar7;
      }

      local_EAX_1611 =
           st::fn_006ACF0D(param_3->field_000C,param_3->field_0010,param_3->field_0014,0,0,0);
      if (local_EAX_1611 != 0) {
        local_8 = 8;
        param_3->field_000C = (param_3->field_000C * 10000) / local_EAX_1611;
        param_3->field_0010 = (param_3->field_0010 * 10000) / local_EAX_1611;
        param_3->field_0014 = (param_3->field_0014 * 10000) / local_EAX_1611;
      }
      return local_8;
    }
    return -1;
  }
  if (param_1 == param_2) {
    return 0;
  }
  psVar1 = &SHORT_007ed574 + param_1 * 4;
  psVar2 = &SHORT_007ed572 + param_1 * 4;
  psVar3 = &SHORT_007ed570 + param_1 * 4;
  iVar8 = *(int *)(&DAT_007cfe74 + param_1 * 4);
  iVar5 = (((((int)*psVar1 * st::storage_bit_cast<int>(static_cast<uint32_t>((&SHORT_007ed574)[param_2 * 4])) +
              (int)*psVar2 * st::storage_bit_cast<int>(static_cast<uint32_t>((&SHORT_007ed572)[param_2 * 4])) +
             (int)*psVar3 * st::storage_bit_cast<int>(static_cast<uint32_t>((&SHORT_007ed570)[param_2 * 4]))) * 1000000) / iVar8) * 10000) /
          *(int *)(&DAT_007cfe74 + param_2 * 4);
  if ((iVar5 < 0) && (iVar5 < -0xdac)) {
    return -1;
  }
  iVar4 = iVar5 >> 0x1f;
  iVar9 = iVar5 / 10 + iVar4;
  iVar10 = iVar9 - iVar4;
  if (iVar10 < 0x1f5) {
    if (iVar10 == 500) {
      local_8 = 4;
    }
    else {
      if (iVar10 == -0x14d) {
        local_8 = 7;
        param_3->field_0008 = (iVar8 * 0xc9) / 1000;
        iVar5 = (*(int *)(&DAT_007cfe74 + param_1 * 4) * 10000) / iVar5;
        param_3->field_000C =
             *psVar3 * 1000 -
             ((&SHORT_007ed570)[param_2 * 4] * iVar5 * 1000) / *(int *)(&DAT_007cfe74 + param_2 * 4);
        param_3->field_0010 =
             *psVar2 * 1000 -
             ((&SHORT_007ed572)[param_2 * 4] * iVar5 * 1000) / *(int *)(&DAT_007cfe74 + param_2 * 4);
        iVar8 = *psVar1 * 1000 -
                ((&SHORT_007ed574)[param_2 * 4] * iVar5 * 1000) /
                *(int *)(&DAT_007cfe74 + param_2 * 4);
        param_3->field_0014 = iVar8;

        iVar5 = st::fn_006ACF0D(param_3->field_000C,param_3->field_0010,iVar8,0,0,0);
        param_3->field_000C = (param_3->field_000C * -10000) / iVar5;
        param_3->field_0010 = (param_3->field_0010 * -10000) / iVar5;
        iVar8 = param_3->field_0014 * -5;
        goto LAB_0060fe02;
      }
      if (iVar9 == iVar4) {
        param_3->field_0008 = (iVar8 * 0xc9) / 1000;
        param_3->field_000C = st::machine_word_boundary_cast<int>((&SHORT_007ed570)[param_2 * 4] * -10000);
        param_3->field_0010 = st::machine_word_boundary_cast<int>((&SHORT_007ed572)[param_2 * 4] * -10000);
        iVar8 = st::machine_word_boundary_cast<int>((&SHORT_007ed574)[param_2 * 4] * -10000);
        param_3->field_0014 = iVar8;

        local_EAX_433 = st::fn_006ACF0D(param_3->field_000C,param_3->field_0010,iVar8,0,0,0);
        param_3->field_000C = (param_3->field_000C * 10000) / local_EAX_433;
        param_3->field_0010 = (param_3->field_0010 * 10000) / local_EAX_433;
        param_3->field_0014 = (param_3->field_0014 * 10000) / local_EAX_433;
        return 6;
      }
      if (iVar10 != 0x14d) {
        return -1;
      }
      local_8 = 5;
    }
  }
  else if (iVar10 == 0x241) {
    local_8 = 3;
  }
  else if (iVar10 == 0x2c3) {
    local_8 = 2;
  }
  else {
    if (iVar10 != 0x330) {
      return -1;
    }
    local_8 = 1;
  }
  param_3->field_0008 = (iVar8 * 0xc9) / 1000;
  iVar5 = (*(int *)(&DAT_007cfe74 + param_1 * 4) * 10000) / iVar5;
  param_3->field_000C =
       *psVar3 * 1000 -
       ((&SHORT_007ed570)[param_2 * 4] * iVar5 * 1000) / *(int *)(&DAT_007cfe74 + param_2 * 4);
  param_3->field_0010 =
       *psVar2 * 1000 -
       ((&SHORT_007ed572)[param_2 * 4] * iVar5 * 1000) / *(int *)(&DAT_007cfe74 + param_2 * 4);
  iVar8 = *psVar1 * 1000 -
          ((&SHORT_007ed574)[param_2 * 4] * iVar5 * 1000) / *(int *)(&DAT_007cfe74 + param_2 * 4);
  param_3->field_0014 = iVar8;

  iVar5 = st::fn_006ACF0D(param_3->field_000C,param_3->field_0010,iVar8,0,0,0);
  param_3->field_000C = (param_3->field_000C * 10000) / iVar5;
  param_3->field_0010 = (param_3->field_0010 * 10000) / iVar5;
  iVar8 = param_3->field_0014 * 5;
LAB_0060fe02:
  param_3->field_0014 = (iVar8 * 2000) / iVar5;
  return local_8;
}
