#include "st/generated.hpp"
// Generated translation unit: source/recovered/by_address/004E.cpp

// 004E0040 FUN_004e0040
#line 4 "decomp/ST.exe/functions/004E0040/decomp.c"
undefined4 __fastcall st::fn_004E0040(RecoveredRecordView_004E0040_BB411413 *param_1)

{
  uint *this;
  int iVar1;

  param_1->field_04D0 = 0;
  param_1->field_04D4 = 0;
  param_1->field_04D8 = 0xffffffff;
  param_1->field_04E0 = 0;
  param_1->field_04E4 = 0;
  param_1->field_04E8 = 0;
  this = st::fn_00405E48(param_1->field_05B0,param_1->field_05B4,param_1->field_05B8);
  if (this == nullptr) goto LAB_004e0119;
  /* ST_CALLSITE[004E009D]: CALL dword ptr [EAX + 0x2c]; [STIndirectCallsiteApplier] exact slot 0x2C; mode=structural-presentation; signature=__thiscall;/undefined4;pointer:/void */
  iVar1 = STStructuralVirtualCall<undefined4>(this, 0x2C);
  param_1->field_04DC = iVar1;
  switch(param_1->field_05AC) {
  case 0x38:
    if (iVar1 != 0xdc) break;
    goto LAB_004e00e5;
  case 0x39:
  case 0x5e:
    if (iVar1 == 0xdd) goto LAB_004e00e5;
    break;
  case 0x4f:
    goto joined_r0x004e00e3;
  case 0x61:
joined_r0x004e00e3:
    if (iVar1 == 0xde) {
LAB_004e00e5:
      param_1->field_04D4 = 1;
    }
  }
  if (param_1->field_04D4 != 0) {
    param_1->field_04E0 = STField<undefined4>(this,0x259);
    st::fn_0040519B(this,param_1->field_0018,(ushort)param_1->field_0024,param_1->field_0032);
  }
LAB_004e0119:
  if (param_1->field_05AC == 0x61) {
    param_1->field_0518 = 0;
    param_1->field_0520 = param_1->field_04E0;
    param_1->field_051C = 0;
    param_1->field_0524 = g_playSystem_00802A38->field_00E4;
    if (param_1->field_04E0 != 0) {
      param_1->field_0528 = 6;
    }

    st::fn_00403094(param_1->field_0024);
  }
  return 0;
}

// 004E0220 FUN_004e0220
#line 4 "decomp/ST.exe/functions/004E0220/decomp.c"
/* [STPrototypeApplier] Propagated return.
   Evidence: 004E0220 returns zeroed full register at 004E022F @ 004E0231 */

uint __fastcall st::fn_004E0220(RecoveredRecordView_004E0250_21BF6808 *param_1)

{
  if (*(int *)&param_1->field_0x231 == 0) {
    st::fn_00405EE8(param_1);
  }
  return 0;
}

// 004E0250 FUN_004e0250
#line 4 "decomp/ST.exe/functions/004E0250/decomp.c"
void __fastcall st::fn_004E0250(RecoveredRecordView_004E0250_21BF6808 *param_1)

{
  uint *this;
  int iVar1;
  /* ST_PSEUDO[return_width_artifact]: candidate call-output artifact: verify return width, clobbers, or x87 state */
  undefined2 extraout_var;

  if (param_1->field_04D4 != 0) {
    return;
  }
  this = st::fn_00405E48(param_1->field_05B0,param_1->field_05B4,param_1->field_05B8);
  if (this == nullptr) {
    return;
  }
  /* ST_CALLSITE[004E0291]: CALL dword ptr [EAX + 0x2c]; [STIndirectCallsiteApplier] exact slot 0x2C; mode=structural-presentation; signature=__thiscall;/undefined4;pointer:/void */
  iVar1 = STStructuralVirtualCall<undefined4>(this, 0x2C);
  param_1->field_04DC = iVar1;
  switch(param_1->field_05AC) {
  case 0x38:
    if (iVar1 != 0xdc) goto cf_common_exit_004E02E4;
    break;
  case 0x39:
  case 0x5e:
    if (iVar1 != 0xdd) goto cf_common_exit_004E02E4;
    break;
  default:
    goto cf_common_exit_004E02E4;
  case 0x4f:
    goto joined_r0x004e02dc;
  case 0x61:
joined_r0x004e02dc:
    if (iVar1 != 0xde) goto cf_common_exit_004E02E4;
  }
  param_1->field_04D4 = 1;
cf_common_exit_004E02E4:
  if (param_1->field_04D4 != 0) {
    param_1->field_04E0 = STField<undefined4>(this,0x259);
    st::fn_0040519B(this,param_1->field_0018,(ushort)param_1->field_0024,param_1->field_0032);
    if (param_1->field_05AC == 0x61) {
      param_1->field_0520 = param_1->field_04E0;
      if (param_1->field_04E0 != 0) {
        param_1->field_0528 = 6;
        return;
      }
    }
    else {
      /* ST_CALLSITE[004E0347]: CALL 0x0040494e; direct=0040494E STAllPlayersC::_ChangeMD */
      /* ST_PSEUDO[return_width_artifact]: candidate call-output artifact: verify return width, clobbers, or x87 state */
      st::fn_0040494E
                (g_allPlayers_007FA174,1,(int *)param_1->field_0024,
                 CONCAT22(extraout_var,param_1->field_0032));
    }
  }
  return;
}

// 004E03E0 FUN_004e03e0
#line 4 "decomp/ST.exe/functions/004E03E0/decomp.c"
undefined4 __fastcall st::fn_004E03E0(RecoveredRecordView_004E03E0_0D470130 *param_1)

{
  RecoveredRecordView_00580570_55CB0282 *this;

  if (((param_1->field_0245 == 1) || (param_1->field_0245 == 6)) && (param_1->field_04D4 != 0)) {
    this = (RecoveredRecordView_00580570_55CB0282 *)
           /* ST_CALLSITE[004E0419]: CALL 0x00405e48; direct=00405E48 thunk_FUN_004d85e0; [STCallResultViewApplier] presentation_only; exact direct-call result=pointer:/STResourceC; source view only; no Ghidra override */
           st::fn_00405E48(param_1->field_05B0,param_1->field_05B4,param_1->field_05B8);
    if (this != nullptr) {
      /* ST_CALLSITE[004E042F]: CALL 0x00402973; direct=00402973 STResourceC::SetResource */
      st::fn_00402973(reinterpret_cast<STResourceC *>(this),param_1->field_04E0,1);
      param_1->field_04E0 = 0;
      st::fn_00402C34(this);
      param_1->field_04D4 = 0;
    }
  }
  if (param_1->field_05AC == 0x61) {

    st::fn_004013F7(param_1->field_0024);
  }
  return 0;
}

// 004E0830 FUN_004e0830
#line 4 "decomp/ST.exe/functions/004E0830/decomp.c"
/* [STSwitchEnumApplier] Switch target field_05AC uses
   /SubmarineTitans/Recovered/Enums/TLOBaseTy_field_05ACState. Cases:
   CASE_32=50;CASE_39=57;CASE_3B=59;CASE_40=64;CASE_45=69;CASE_49=73;CASE_4E=78;CASE_4F=79;CASE_52=82;CASE_5C=92;CASE_5E=94;CASE_5F=95;CASE_60=96;CASE_69=105;CASE_70=112;CASE_72=114

   [STSwitchEnumApplier] Switch target field_04D0 uses
   /SubmarineTitans/Recovered/Enums/TLOBaseTy_field_04D0State. Cases:
   CASE_0=0;CASE_1=1;CASE_2=2;CASE_3=3;CASE_4=4;CASE_5=5;CASE_6=6

   [STSwitchEnumApplier] Switch target field_05AC uses
   /SubmarineTitans/Recovered/Enums/TLOBaseTy_field_05ACState. Cases:
   CASE_32=50;CASE_36=54;CASE_39=57;CASE_3B=59;CASE_3D=61;CASE_40=64;CASE_45=69;CASE_49=73;CASE_4E=78;CASE_4F=79;CASE_52=82;CASE_5C=92;CASE_5D=93;CASE_5E=94;CASE_5F=95;CASE_60=96;CASE_68=104;CASE_69=105;CASE_6A=106;CASE_70=112;CASE_72=114

   [STSwitchEnumApplier] Switch target field_04D0 uses
   /SubmarineTitans/Recovered/Enums/TLOBaseTy_field_04D0State. Cases:
   CASE_0=0;CASE_1=1;CASE_2=2;CASE_3=3;CASE_4=4;CASE_5=5;CASE_6=6;CASE_32=50;CASE_40=64;CASE_49=73;CASE_5C=92

   [STSwitchEnumApplier] Switch target field_05AC uses
   /SubmarineTitans/Recovered/Enums/TLOBaseTy_field_05ACState. Cases:
   CASE_32=50;CASE_33=51;CASE_34=52;CASE_35=53;CASE_36=54;CASE_37=55;CASE_38=56;CASE_39=57;CASE_3A=58;CASE_3B=59;CASE_3D=61;CASE_40=64;CASE_41=65;CASE_43=67;CASE_45=69;CASE_48=72;CASE_49=73;CASE_4C=76;CASE_4D=77;CASE_4E=78;CASE_4F=79;CASE_52=82;CASE_54=84;CASE_55=85;CASE_56=86;CASE_57=87;CASE_58=88;CASE_59=89;CASE_5A=90;CASE_5B=91;CASE_5C=92;CASE_5D=93;CASE_5E=94;CASE_5F=95;CASE_60=96;CASE_61=97;CASE_63=99;CASE_64=100;CASE_68=104;CASE_69=105;CASE_6A=106;CASE_6C=108;CASE_6E=110;CASE_6F=111;CASE_70=112;CASE_72=114;CASE_73=115

   [STSwitchEnumApplier] Switch target field_05AC uses
   /SubmarineTitans/Recovered/Enums/TLOBaseTy_field_05ACState. Cases:
   CASE_0=0;CASE_1=1;CASE_2=2;CASE_3=3;CASE_32=50;CASE_33=51;CASE_34=52;CASE_35=53;CASE_36=54;CASE_37=55;CASE_38=56;CASE_39=57;CASE_3A=58;CASE_3B=59;CASE_3C=60;CASE_3D=61;CASE_3E=62;CASE_3F=63;CASE_40=64;CASE_41=65;CASE_42=66;CASE_43=67;CASE_44=68;CASE_45=69;CASE_46=70;CASE_47=71;CASE_48=72;CASE_49=73;CASE_4A=74;CASE_4B=75;CASE_4C=76;CASE_4D=77;CASE_4E=78;CASE_4F=79;CASE_50=80;CASE_51=81;CASE_52=82;CASE_53=83;CASE_54=84;CASE_55=85;CASE_56=86;CASE_57=87;CASE_58=88;CASE_59=89;CASE_5A=90;CASE_5B=91;CASE_5C=92;CASE_5D=93;CASE_5E=94;CASE_5F=95;CASE_60=96;CASE_61=97;CASE_62=98;CASE_63=99;CASE_64=100;CASE_66=102;CASE_67=103;CASE_68=104;CASE_69=105;CASE_6A=106;CASE_6B=107;CASE_6C=108;CASE_6D=109;CASE_6E=110;CASE_6F=111;CASE_70=112;CASE_71=113;CASE_72=114;CASE_73=115;CASE_96=150;CASE_97=151;CASE_98=152;CASE_99=153;CASE_9A=154;CASE_A6=166;CASE_A7=167;CASE_A9=169;CASE_AB=171;CASE_AC=172;CASE_AD=173;CASE_AE=174;CASE_B3=179;CASE_B5=181;CASE_B8=184;CASE_BC=188;CASE_BD=189;CASE_BE=190

   [STSwitchEnumApplier] Switch target field_05AC uses
   /SubmarineTitans/Recovered/Enums/TLOBaseTy_field_05ACState. Cases:
   CASE_0=0;CASE_1=1;CASE_2=2;CASE_3=3;CASE_32=50;CASE_33=51;CASE_34=52;CASE_35=53;CASE_36=54;CASE_37=55;CASE_38=56;CASE_39=57;CASE_3A=58;CASE_3B=59;CASE_3C=60;CASE_3D=61;CASE_3E=62;CASE_3F=63;CASE_40=64;CASE_41=65;CASE_42=66;CASE_43=67;CASE_44=68;CASE_45=69;CASE_46=70;CASE_47=71;CASE_48=72;CASE_49=73;CASE_4A=74;CASE_4B=75;CASE_4C=76;CASE_4D=77;CASE_4E=78;CASE_4F=79;CASE_50=80;CASE_51=81;CASE_52=82;CASE_53=83;CASE_54=84;CASE_55=85;CASE_56=86;CASE_57=87;CASE_58=88;CASE_59=89;CASE_5A=90;CASE_5B=91;CASE_5C=92;CASE_5D=93;CASE_5E=94;CASE_5F=95;CASE_60=96;CASE_61=97;CASE_62=98;CASE_63=99;CASE_64=100;CASE_65=101;CASE_66=102;CASE_67=103;CASE_68=104;CASE_69=105;CASE_6A=106;CASE_6B=107;CASE_6C=108;CASE_6D=109;CASE_6E=110;CASE_6F=111;CASE_70=112;CASE_71=113;CASE_72=114;CASE_73=115;CASE_96=150;CASE_97=151;CASE_98=152;CASE_99=153;CASE_9A=154;CASE_A6=166;CASE_A7=167;CASE_A9=169;CASE_AB=171;CASE_AC=172;CASE_AD=173;CASE_AE=174;CASE_B3=179;CASE_B5=181;CASE_B8=184;CASE_BC=188;CASE_BD=189;CASE_BE=190
    */

undefined4 __fastcall st::fn_004E0830(TLOBaseTy *param_1)

{
  TLOBaseTy_field_05ACState TVar1;
  int iVar2;
  STAppC *pSVar3;
  byte *pbVar4;
  byte bVar5;
  short sVar6;
  int iVar8;
  uint uVar9;
  int uVar10;
  TLOBaseTyVTable *pTVar10;
  int iVar7;
  int uVar11;
  uint uVar12;
  STResourceC *this;
  short sVar13;
  short sVar14;
  uint uVar15;
  uint uVar16;
  ushort uVar17;
  ushort uVar18;
  ushort uVar19;
  uint uVar20;
  char *pcVar21;
  int *piVar22;
  char cVar23;
  ushort uVar24;
  uint uVar25;
  if (param_1->field_04D0 == CASE_1) {
    if (*(int *)&param_1->field_01F5->field_0x1a4 == *(int *)&param_1->field_01F5->field_0x1a0) {
      uVar12 = param_1->field_04E0[2];
      if (uVar12 == 1) {
        if (param_1->field_04E0[1] == 0) {
          param_1->field_04E0[2] = 3;

          st::fn_00402ED7(reinterpret_cast<RecoveredRecordView_004E04A0_E5D04031 *>(param_1));
          switch(param_1->field_05AC) {
          case CASE_39:
switchD_004e08b2_caseD_39:
            pTVar10 = param_1->vtable;
            /* ST_CALLSITE[004E0957]: CALL 0x004049b7; direct=004049B7 LookupRecordByte */
            bVar5 = st::fn_004049B7((char)param_1->field_023D);
            /* ST_CALLSITE[004E096E]: CALL dword ptr [EDI + 0x90] */
            (*pTVar10->vfunc_90)(param_1,3,(-(ushort)(bVar5 != 2) & 0xff3a) + 0x2e9);
            break;
          case CASE_3B:
switchD_004e08b2_caseD_3b:
            pTVar10 = param_1->vtable;
            /* ST_CALLSITE[004E09C8]: CALL 0x004049b7; direct=004049B7 LookupRecordByte */
            bVar5 = st::fn_004049B7((char)param_1->field_023D);
            /* ST_CALLSITE[004E09DF]: CALL dword ptr [EDI + 0x90] */
            (*pTVar10->vfunc_90)(param_1,3,(-(ushort)(bVar5 != 2) & 0xff3a) + 0x2f6);
            break;
          case CASE_4F:
switchD_004e08b2_caseD_4f:
            pTVar10 = param_1->vtable;
            /* ST_CALLSITE[004E0988]: CALL 0x004049b7; direct=004049B7 LookupRecordByte */
            bVar5 = st::fn_004049B7((char)param_1->field_023D);
            /* ST_CALLSITE[004E099F]: CALL dword ptr [EDI + 0x90] */
            (*pTVar10->vfunc_90)(param_1,3,(-(ushort)(bVar5 != 2) & 0xff32) + 0x34f);
            break;
          case CASE_5E:
switchD_004e08b2_caseD_5e:
            /* ST_CALLSITE[004E093D]: CALL dword ptr [EAX + 0x90] */
            param_1->vfunc_90(3,0x3aa);
            break;
          case CASE_60:
            /* ST_CALLSITE[004E08C3]: CALL dword ptr [EAX + 0x90] */
            param_1->vfunc_90(3,0x3b9);
          }
        }
        else {
          param_1->field_04E0[2] = 2;
LAB_004e0a1f:

          st::fn_00402ED7(reinterpret_cast<RecoveredRecordView_004E04A0_E5D04031 *>(param_1));
        }
      }
      else if (uVar12 == 2) {
        if (param_1->field_04E0[1] == 0) {
          param_1->field_04E0[2] = 3;

          st::fn_00402ED7(reinterpret_cast<RecoveredRecordView_004E04A0_E5D04031 *>(param_1));
          switch(param_1->field_05AC) {
          case CASE_39:
            goto switchD_004e08b2_caseD_39;
          case CASE_3B:
            goto switchD_004e08b2_caseD_3b;
          case CASE_4F:
            goto switchD_004e08b2_caseD_4f;
          case CASE_52:
            pTVar10 = param_1->vtable;
            /* ST_CALLSITE[004E09F6]: CALL 0x004049b7; direct=004049B7 LookupRecordByte */
            bVar5 = st::fn_004049B7((char)param_1->field_023D);
            /* ST_CALLSITE[004E0A0D]: CALL dword ptr [EDI + 0x90] */
            (*pTVar10->vfunc_90)(param_1,3,(-(ushort)(bVar5 != 2) & 0xff3b) + 0x35c);
            break;
          case CASE_5E:
            goto switchD_004e08b2_caseD_5e;
          case CASE_60:
            /* ST_CALLSITE[004E09B1]: CALL dword ptr [EAX + 0x90] */
            param_1->vfunc_90(3,0x3b9);
          }
        }
        else {
          TVar1 = param_1->field_05AC;
          if (((TVar1 == CASE_3B) || (TVar1 == CASE_60)) || (TVar1 == CASE_52)) goto LAB_004e0a1f;
        }
      }
      else if (uVar12 == 3) {
        param_1->field_04E0[2] = 0;
        goto LAB_004e0a1f;
      }
    }
    if (param_1->field_04E0[1] == 0) {
      if (param_1->field_05AC == CASE_4F) {
        /* ST_CALLSITE[004E0A41]: CALL 0x004049b7; direct=004049B7 LookupRecordByte */
        bVar5 = st::fn_004049B7(*(char *)&param_1->field_0024);
        iVar8 = 0xe;
        if (bVar5 != 2) goto LAB_004e0a4f;
      }
      else {
LAB_004e0a4f:
        iVar8 = 0xc;
      }
      if ((*(int *)(&param_1->field_01F5->field_0x18 + iVar8 * 0x24) ==
           *(int *)(&param_1->field_01F5->field_0x14 + iVar8 * 0x24)) &&
         (param_1->field_04E0[2] == 0)) {
        param_1->field_04D0 = CASE_0;
        /* ST_CALLSITE[004E0A7D]: CALL 0x00402cf7; direct=00402CF7 TLOBaseTy::RotateSpr */
        st::fn_00402CF7(param_1,1);
      }
    }
  }
  if ((param_1->field_05AC != CASE_52) && (param_1->field_05AC != CASE_5F))
  goto switchD_004e0aad_default;
  switch(param_1->field_04D0) {
  case CASE_2:
    uVar12 = param_1->field_05B4;
    iVar8 = uVar12 + 2;
    if ((int)uVar12 < iVar8) {
      uVar20 = param_1->field_05B0;
      do {
        if ((int)uVar20 < st::storage_bit_cast<int>(static_cast<uint32_t>(uVar20 + 2))) {
          sVar14 = (short)param_1->field_05B8 + 1;
          uVar9 = uVar20;
          do {
            sVar6 = (short)uVar9;
            if (((sVar6 < 0) || (g_worldGrid.sizeX <= sVar6)) ||
               ((sVar13 = (short)uVar12, sVar13 < 0 ||
                ((((g_worldGrid.sizeY <= sVar13 || (sVar14 < 0)) || (g_worldGrid.sizeZ <= sVar14))
                 || (STGridAt3D(g_worldGrid, sVar6, sVar13, sVar14).objects[0] ==
                     nullptr)))))) {
              param_1->field_04E0[4] = uVar9;
              iVar8 = param_1->field_05B8;
              param_1->field_04E0[3] = 1;
              param_1->field_04E0[5] = uVar12;
              param_1->field_04E0[6] = iVar8 + 1;
              if (g_tLOFake_00800BCC == nullptr) {

                st::fn_004032B5();
              }
              /* ST_CALLSITE[004E0BB2]: CALL 0x00401582; direct=00401582 TLOFakeTy::sub_004D0970 */
              st::fn_00401582
                        (g_tLOFake_00800BCC,param_1->field_04E0[4],param_1->field_04E0[5],
                         param_1->field_04E0[6]);
              param_1->field_04D0 = CASE_3;
              iVar8 = param_1->field_05B4;
              param_1->field_04E0[7] = param_1->field_05B0 * 0xc9 + 0xdc;
              iVar2 = param_1->field_05B8;
              param_1->field_04E0[8] = iVar8 * 0xc9 + 100;
              param_1->field_04E0[9] = iVar2 * 0xc9 - 0x28;

              st::fn_00401F0F(reinterpret_cast<RecoveredRecordView_004EC0F0_2BA6D5E3 *>(param_1));
              /* ST_CALLSITE[004E0C11]: CALL 0x00402cf7; direct=00402CF7 TLOBaseTy::RotateSpr */
              st::fn_00402CF7(param_1,0);
              if (param_1->field_05AC == CASE_52) {
                pTVar10 = param_1->vtable;
                /* ST_CALLSITE[004E0C30]: CALL 0x004049b7; direct=004049B7 LookupRecordByte */
                bVar5 = st::fn_004049B7((char)param_1->field_023D);
                /* ST_CALLSITE[004E0C47]: CALL dword ptr [EDI + 0x90] */
                (*pTVar10->vfunc_90)(param_1,3,(-(ushort)(bVar5 != 2) & 0xff3b) + 0x35e);
                goto switchD_004e0aad_default;
              }
              if (param_1->field_05AC != CASE_5F) goto switchD_004e0aad_default;
              pTVar10 = param_1->vtable;
              uVar24 = 0x3b1;
              goto LAB_004e0f14;
            }
            uVar9 = uVar9 + 1;
          } while ((int)uVar9 < st::storage_bit_cast<int>(static_cast<uint32_t>(uVar20 + 2)));
        }
        uVar12 = uVar12 + 1;
      } while ((int)uVar12 < iVar8);
    }
    break;
  case CASE_3:

    iVar8 = st::fn_004042AF(&param_1->field_01D5,'\x0e');
    if (((int)param_1->field_01F5->field_020C <= iVar8) && (param_1->field_04DC != 0)) {
      pSVar3 = param_1->field_0010;
      pbVar4 = param_1->field_0024;
      param_1->field_04E0[10] = 0;
      if (pbVar4 == (byte *)(uint)(byte)pSVar3->field_112D) {
        st::fn_00402D5B(0,(float)param_1->field_01F9,(float)param_1->field_01FD);
      }
      param_1->field_04D0 = CASE_4;
      param_1->field_04E0[0xc] = 0;
      param_1->field_04E0[0xd] = g_playSystem_00802A38->field_00E4;
      /* ST_CALLSITE[004E0CE5]: CALL 0x00402cf7; direct=00402CF7 TLOBaseTy::RotateSpr */
      st::fn_00402CF7(param_1,0);
    }
    break;
  case CASE_4:
    if ((int)param_1->field_04E0[0xc] < 0x1e) break;
    /* ST_CALLSITE[004E0D17]: CALL 0x00401dd4; direct=00401DD4 TLOFakeTy::sub_004D0A80 */
    st::fn_00401DD4
              (g_tLOFake_00800BCC,param_1->field_04E0[4],param_1->field_04E0[5],
               param_1->field_04E0[6]);
    piVar22 = param_1->field_0018;
    uVar12 = param_1->field_04E0[6];
    uVar20 = param_1->field_04E0[5];
    uVar25 = 0x5a;
    uVar9 = param_1->field_04E0[4];
    pcVar21 = nullptr;
    uVar19 = (ushort)param_1->field_04E0[9];
    uVar18 = (ushort)param_1->field_04E0[8];
    uVar17 = (ushort)param_1->field_04E0[7];
    uVar16 = param_1->field_04E0[0];
    uVar15 = param_1->field_04DC;
    cVar23 = *(char *)&param_1->field_0024;
    param_1->field_04E0[3] = 0;
    /* ST_CALLSITE[004E0D6B]: CALL 0x004049b7; direct=004049B7 LookupRecordByte */
    bVar5 = st::fn_004049B7(cVar23);

    st::fn_0040588F(st::machine_word_boundary_cast<undefined4>(param_1->field_0024),(uint)bVar5,uVar15,uVar16,uVar17,uVar18,uVar19,uVar9,
                       uVar20,uVar12,pcVar21,st::machine_word_boundary_cast<undefined4>(piVar22),uVar25);
    if (param_1->field_0024 == (byte *)(uint)(byte)param_1->field_0010->field_112D) {
      st::fn_00402D5B(0,(float)param_1->field_01F9,(float)param_1->field_01FD);
      /* ST_CALLSITE[004E0DB5]: CALL 0x004049b7; direct=004049B7 LookupRecordByte */
      uVar10 = st::fn_004049B7(*(char *)&param_1->field_0024);
      uVar10 = (int)(byte)uVar10;
      if (uVar10 == 1) {
        pTVar10 = param_1->vtable;
        uVar24 = 0x6b;
LAB_004e0de2:
        /* ST_CALLSITE[004E0DE6]: CALL dword ptr [EAX + 0x90] */
        (*pTVar10->vfunc_90)(param_1,6,uVar24);
      }
      else if (uVar10 == 2) {
        /* ST_CALLSITE[004E0DD6]: CALL dword ptr [EDX + 0x90] */
        param_1->vfunc_90(6,0x6c);
      }
      else if (uVar10 == 3) {
        pTVar10 = param_1->vtable;
        uVar24 = 0x6d;
        goto LAB_004e0de2;
      }
    }
    param_1->field_04D0 = CASE_5;
    /* ST_CALLSITE[004E0DF4]: CALL 0x00403616; direct=00403616 TLOBaseTy::sub_004CBF70 */
    st::fn_00403616(param_1);
    /* ST_CALLSITE[004E0DFC]: CALL 0x00402cf7; direct=00402CF7 TLOBaseTy::RotateSpr */
    st::fn_00402CF7(param_1,0);
    TVar1 = param_1->field_05AC;
    if (TVar1 != CASE_52) {
joined_r0x004e0f0b:
      if (TVar1 == CASE_5F) {
        pTVar10 = param_1->vtable;
        uVar24 = 0x3b2;
LAB_004e0f14:
        /* ST_CALLSITE[004E0F18]: CALL dword ptr [EDX + 0x90] */
        (*pTVar10->vfunc_90)(param_1,3,uVar24);
      }
      break;
    }
    cVar23 = (char)param_1->field_023D;
    pTVar10 = param_1->vtable;
    goto LAB_004e0e15;
  case CASE_5:

    iVar8 = st::fn_004042AF(&param_1->field_01D5,'\x0e');
    if (iVar8 == param_1->field_01F5->field_020C) {
      param_1->field_04D0 = CASE_0;
      param_1->field_04DC = 0;
      param_1->field_04E0[10] = 0;
      /* ST_CALLSITE[004E0E7E]: CALL 0x00403616; direct=00403616 TLOBaseTy::sub_004CBF70 */
      st::fn_00403616(param_1);
      /* ST_CALLSITE[004E0E86]: CALL 0x00402cf7; direct=00402CF7 TLOBaseTy::RotateSpr */
      st::fn_00402CF7(param_1,0);
    }
    break;
  case CASE_6:
    if (((param_1->field_04E0[7] != param_1->field_05B0 * 0xc9 + 0xdcU) ||
        (param_1->field_04E0[8] != param_1->field_05B4 * 0xc9 + 100U)) ||
       (param_1->field_04E0[9] != param_1->field_05B8 * 0xc9 - 0x28U)) break;
    param_1->field_04D0 = CASE_5;
    /* ST_CALLSITE[004E0EEA]: CALL 0x00402cf7; direct=00402CF7 TLOBaseTy::RotateSpr */
    st::fn_00402CF7(param_1,0);
    TVar1 = param_1->field_05AC;
    if (TVar1 != CASE_52) goto joined_r0x004e0f0b;
    cVar23 = (char)param_1->field_023D;
    pTVar10 = param_1->vtable;
LAB_004e0e15:
    /* ST_CALLSITE[004E0E1B]: CALL 0x004049b7; direct=004049B7 LookupRecordByte */
    bVar5 = st::fn_004049B7(cVar23);
    /* ST_CALLSITE[004E0E32]: CALL dword ptr [EDI + 0x90] */
    (*pTVar10->vfunc_90)(param_1,3,(-(ushort)(bVar5 != 2) & 0xff3b) + 0x35f);
  }
switchD_004e0aad_default:
  if ((param_1->field_05AC == CASE_61) && (param_1->field_04E0[0] != 0)) {

    iVar7 = st::fn_00405D80((int)param_1->field_0024);

    uVar11 = st::fn_004036A7((int)param_1->field_0024);
    if ((uVar11 < iVar7) &&
       (st::machine_word_boundary_cast<uint>(param_1->field_04E0[0x12] + param_1->field_04E0[0x11]) <= g_playSystem_00802A38->field_00E4))
    {
      param_1->field_04E0[0x11] = g_playSystem_00802A38->field_00E4;
      if ((int)DAT_007be8c4 <= (int)param_1->field_04E0[0xe]) {

        st::fn_00401690(reinterpret_cast<RecoveredRecordView_004E1310_CAFD722B *>(param_1));
      }
      uVar12 = st::machine_word_boundary_cast<uint>(param_1->field_04E0[0] - 5);
      param_1->field_04E0[0] = uVar12;
      if ((int)uVar12 < 0) {
        param_1->field_04E0[0] = 0;
      }
      uVar12 = st::machine_word_boundary_cast<uint>(param_1->field_04E0[0xe] + 5);
      param_1->field_04E0[0xe] = uVar12;
      if ((int)DAT_007be8c4 < (int)uVar12) {
        param_1->field_04E0[0xe] = DAT_007be8c4;
      }
      /* ST_CALLSITE[004E0FF5]: CALL 0x00405e48; direct=00405E48 thunk_FUN_004d85e0; [STCallResultViewApplier] readability_validated; exact direct-call result=pointer:/STResourceC; signature=__stdcall;pointer:/STResourceC;/int;/int;/int */
      this = st::pointer_boundary_cast<STResourceC *>(st::fn_00405E48(param_1->field_05B0,param_1->field_05B4,param_1->field_05B8));
      if (this != nullptr) {
        /* ST_CALLSITE[004E1009]: CALL 0x00402973; direct=00402973 STResourceC::SetResource */
        st::fn_00402973(this,param_1->field_04E0[0],1);
      }
      if ((param_1->field_04E0[0] == 0) &&
         (param_1->field_0024 == (byte *)(uint)(byte)param_1->field_0010->field_112D)) {
        /* ST_CALLSITE[004E1035]: CALL dword ptr [EDX + 0x90] */
        param_1->vfunc_90(4,0x3bd);
      }
    }
  }
  return 0;
}

// 004E1310 FUN_004e1310
#line 4 "decomp/ST.exe/functions/004E1310/decomp.c"
undefined4 __fastcall st::fn_004E1310(RecoveredRecordView_004E1310_CAFD722B *param_1)

{
  uint uVar1;

  /* ST_CALLSITE[004E1324]: CALL 0x004053f3; direct=004053F3 STAllPlayersC::sub_004E4270 */
  st::fn_004053F3(g_allPlayers_007FA174,param_1->field_0024,param_1->field_0518);
  uVar1 = g_playSystem_00802A38->field_00E4;
  param_1->field_051C = param_1->field_051C + param_1->field_0518;
  param_1->field_0524 = uVar1;
  param_1->field_0518 = 0;
  /* ST_PSEUDO[raw_pointer_offset]: candidate structure field after proof; otherwise retain buffer arithmetic */
  if (param_1->field_0024 == (uint)*(byte *)(param_1->field_0010 + 0x112d)) {
    /* ST_CALLSITE[004E1372]: CALL 0x00404b8d; direct=00404B8D STAllPlayersC::sub_004D8B70 */
    st::fn_00404B8D(g_allPlayers_007FA174,(char)param_1->field_0024);
  }
  return 0;
}

// 004E13A0 FUN_004e13a0
#line 4 "decomp/ST.exe/functions/004E13A0/decomp.c"
/* [STAbiConsistencyApplier] machine_parameter_pointer_role target=parameter:0: parameter=/void *32
   Evidence: generic machine-word parameter reaches only unscaled address bases: direct_reads=1,
   pointer_dereferences=5, scalar_uses=0; sites=004E13A6 dereference: MOV EAX,dword ptr [ESI + 0x24]
   | 004E13A9 dereference: MOV ECX,dword ptr [ESI + 0x23d] | 004E13C0 dereference: MOV CL,byte ptr
   [ESI + 0x24] | 004E13C5 dereference: MOV EAX,dword ptr [ESI + 0x235] | 004E13F6 dereference: MOV
   ESI,dword ptr [ESI + 0x5ac] */

undefined4 __fastcall st::fn_004E13A0(void *param_1)

{
  int iVar1;
  byte bVar2;
  byte bVar3;
  uint uVar4;
  uVar4 = 0;
  if (STField<int>(param_1,0x24) != STField<int>(param_1,0x23d)) {
    /* ST_CALLSITE[004E13BB]: CALL 0x004049b7; direct=004049B7 LookupRecordByte */
    bVar2 = st::fn_004049B7((char)STField<int>(param_1,0x23d));
    iVar1 = STField<int>(param_1,0x235);
    /* ST_CALLSITE[004E13E0]: CALL 0x004049b7; direct=004049B7 LookupRecordByte */
    bVar3 = st::fn_004049B7(STField<char>(param_1,0x24));
    if ((&DAT_007e1984)[(uint)bVar3 + (iVar1 * 3 + (uint)bVar2) * 3] == '\0') {
      return 0;
    }
  }
  switch(STField<undefined4>(param_1,0x5ac)) {
  case 0x38:
  case 0x39:
  case 0x3b:
  case 0x4f:
  case 0x52:
  case 0x5e:
  case 0x5f:
  case 0x60:
    uVar4 = 1;
  }
  return uVar4;
}

// 004E1490 FUN_004e1490
#line 4 "decomp/ST.exe/functions/004E1490/decomp.c"
/* [STPrototypeApplier] Propagated parameter 0.
   Evidence: 0047C050 -> 004E1490 @ 0047C1D3 | 0047C050 -> 004E1490 @ 0047C420
   [STAbiConsistencyApplier] full_eax_return target=return:-1: return=/int Evidence: all observed
   callers consume full EAX (16), none consume AL/AX, and every RET path defines full EAX; generic
   void/unsized transport requires at least two callers; sites=00465C60 @ 004661AB -> read as EAX on
   every CFG path | 00465C60 @ 004667DF -> read as EAX on every CFG path | 00465C60 @ 00466949 ->
   read as EAX on every CFG path | 00465C60 @ 00467A1C -> read as EAX on every CFG path | 00465C60 @
   00468113 -> read as EAX on every CFG path | 00465C60 @ 004682CB -> read as EAX on every CFG path
   | 0046D450 @ 0046D592 -> read as EAX on every CFG path | 0046D450 @ 0046D948 -> read as EAX on
   every CFG path | 0046D450 @ 0046DAD9 -> read as EAX on every CFG path | 0047C050 @ 0047C1D3 ->
   read as EAX on every CFG path | 0047C050 @ 0047C420 -> read as EAX on every CFG path | 004C7860 @
   004C7AA2 -> read as EAX on every CFG path | 004EBAB0 @ 004EBAB8 -> read as EAX on every CFG path
   | 004EBCB0 @ 004EBCB6 -> read as EAX on every CFG path | 005EDA50 @ 005EDB24 -> read as EAX on
   every CFG path | 00662240 @ 0066310D -> read as EAX on every CFG path */

int __fastcall st::fn_004E1490(STBoatC *param_1)

{
  int iVar1;
  byte bVar2;
  byte bVar3;
  int iVar4;

  iVar4 = 0;
  if (param_1->field_0024 != *(int *)&param_1->field_0x23d) {
    /* ST_CALLSITE[004E14AB]: CALL 0x004049b7; direct=004049B7 LookupRecordByte */
    bVar2 = st::fn_004049B7((char)*(int *)&param_1->field_0x23d);
    iVar1 = *(int *)&param_1->field_0x235;
    /* ST_CALLSITE[004E14D0]: CALL 0x004049b7; direct=004049B7 LookupRecordByte */
    bVar3 = st::fn_004049B7((char)param_1->field_0024);
    if ((&DAT_007e1984)[(uint)bVar3 + (iVar1 * 3 + (uint)bVar2) * 3] == '\0') {
      return 0;
    }
  }
  switch(*(undefined4 *)&param_1->field_0x5ac) {
  case 0x38:
  case 0x39:
  case 0x4f:
  case 0x5e:
    if (((*(int *)&param_1->field_0x245 == 0) && (*(int *)&param_1->field_0x4d8 == -1)) &&
       ((*(int *)&param_1->field_0x4d4 != 0 && (*(int *)&param_1->field_0x4d0 == 0)))) {
      iVar4 = 1;
    }
    break;
  case 0x3b:
  case 0x52:
  case 0x5f:
  case 0x60:
    if (((*(int *)&param_1->field_0x245 == 0) && (*(int *)&param_1->field_0x4d8 == -1)) &&
       (*(int *)&param_1->field_0x4d0 == 0)) {
      return 1;
    }
  }
  return iVar4;
}

// 004E15F0 FUN_004e15f0
#line 4 "decomp/ST.exe/functions/004E15F0/decomp.c"
/* [STPrototypeApplier] Propagated parameter 1.
   Evidence: 00465C60 -> 004E15F0 @ 004667FA; /STBoatC+0x18 | 00465C60 -> 004E15F0 @ 0046695D;
   /STBoatC+0x18 | 00465C60 -> 004E15F0 @ 0046813F; /STBoatC+0x18 | 00465C60 -> 004E15F0 @ 004682F0;
   /STBoatC+0x18 | 0046D450 -> 004E15F0 @ 0046D97D; /STBoatC+0x18 | 0046D450 -> 004E15F0 @ 0046DAFF;
   /STBoatC+0x18 */

undefined4 __thiscall st::fn_004E15F0(void *this,uint param_1)

{
  int iVar1;
  byte bVar2;
  byte bVar3;

  if (STField<int>(this,0x24) != STField<int>(this,0x23d)) {
    /* ST_CALLSITE[004E160E]: CALL 0x004049b7; direct=004049B7 LookupRecordByte */
    bVar2 = st::fn_004049B7((char)STField<int>(this,0x23d));
    iVar1 = STField<int>(this,0x235);
    /* ST_CALLSITE[004E1633]: CALL 0x004049b7; direct=004049B7 LookupRecordByte */
    bVar3 = st::fn_004049B7(STField<char>(this,0x24));
    if ((&DAT_007e1984)[(uint)bVar3 + (iVar1 * 3 + (uint)bVar2) * 3] == '\0') {
      return 0;
    }
  }
  if (STField<int>(this,0x4d8) != -1) {
    return 0;
  }
  STField<uint>(this,0x4d8) = param_1;
  return 1;
}

// 004E1690 FUN_004e1690
#line 4 "decomp/ST.exe/functions/004E1690/decomp.c"
/* [STAbiConsistencyApplier] full_eax_return: return=/int Evidence: all observed callers consume
   full EAX (2), none consume AL/AX, and every RET path defines full EAX; sites=00465C60 @ 00468890
   -> XOR XOR EAX,EAX | 0046D450 @ 0046DCB4 -> XOR XOR EAX,EAX */

int __thiscall st::fn_004E1690(void *this,int param_1)

{
  bool bVar1;

  bVar1 = STField<int>(this,0x4d8) == param_1;
  if (bVar1) {
    STField<undefined4>(this,0x4d8) = 0xffffffff;
  }
  return (uint)bVar1;
}

// 004E16D0 FUN_004e16d0
#line 4 "decomp/ST.exe/functions/004E16D0/decomp.c"
undefined4 __thiscall st::fn_004E16D0(void *this,int param_1)

{
  byte bVar1;
  int iVar2;
  int iVar3;

  if ((STField<int>(this,0x4d8) != param_1) || (STField<int>(this,0x4d0) != 0)) {
    return 0;
  }
  STField<undefined4>(this,0x4d0) = 1;
  STField<undefined4>(this,0x4e4) = 1;
  /* ST_CALLSITE[004E170A]: CALL 0x00402cf7; direct=00402CF7 TLOBaseTy::RotateSpr */
  st::fn_00402CF7(static_cast<TLOBaseTy *>(this),1);
  STField<undefined4>(this,0x4e8) = 1;
  switch(STField<undefined4>(this,0x5ac)) {
  case 0x39:
    iVar3 = *(int *)this;
    /* ST_CALLSITE[004E1765]: CALL 0x004049b7; direct=004049B7 LookupRecordByte */
    bVar1 = st::fn_004049B7(STField<char>(this,0x23d));
    iVar2 = (-(uint)(bVar1 != 2) & 0xffffff3a) + 0x2e8;
    break;

  default:
    goto switchD_004e172f_caseD_3a;
  case 0x3b:
    iVar3 = *(int *)this;
    /* ST_CALLSITE[004E17CE]: CALL 0x004049b7; direct=004049B7 LookupRecordByte */
    bVar1 = st::fn_004049B7(STField<char>(this,0x23d));
    iVar2 = (-(uint)(bVar1 != 2) & 0xffffff3a) + 0x2f5;
    break;
  case 0x4f:
    iVar3 = *(int *)this;
    /* ST_CALLSITE[004E178B]: CALL 0x004049b7; direct=004049B7 LookupRecordByte */
    bVar1 = st::fn_004049B7(STField<char>(this,0x23d));
    iVar2 = (-(uint)(bVar1 != 2) & 0xffffff32) + 0x34e;
    break;
  case 0x52:
    iVar3 = *(int *)this;
    /* ST_CALLSITE[004E17F1]: CALL 0x004049b7; direct=004049B7 LookupRecordByte */
    bVar1 = st::fn_004049B7(STField<char>(this,0x23d));
    iVar2 = (-(uint)(bVar1 != 2) & 0xffffff3b) + 0x35b;
    break;
  case 0x5e:
    /* ST_CALLSITE[004E1741]: CALL dword ptr [EDX + 0x90]; [STIndirectCallsiteApplier] exact slot 0x90; mode=structural-presentation; signature=__thiscall;/void;pointer:/void;/undefined4;/undefined4 */
    STStructuralVirtualCall<void>(this, 0x90, 3, 0x3a9);

    st::fn_00402ED7(static_cast<RecoveredRecordView_004E04A0_E5D04031 *>(this));
    return 0;
  case 0x60:
    /* ST_CALLSITE[004E17AA]: CALL dword ptr [EDX + 0x90]; [STIndirectCallsiteApplier] exact slot 0x90; mode=structural-presentation; signature=__thiscall;/void;pointer:/void;/undefined4;/undefined4 */
    STStructuralVirtualCall<void>(this, 0x90, 3, 0x3b8);

    st::fn_00402ED7(static_cast<RecoveredRecordView_004E04A0_E5D04031 *>(this));
    return 0;
  }
  /* ST_CALLSITE[004E1808]: CALL dword ptr [EDI + 0x90]; [STIndirectCallsiteApplier] exact slot 0x90; mode=structural-presentation; signature=__thiscall;/void;pointer:/void;/undefined4;/undefined4 */
  /* ST_PSEUDO[raw_indirect_call]: expected typed vtable or function-table callback call with the machine-proven calling convention */
  (**(code **)(iVar3 + 0x90))(3,iVar2);
switchD_004e172f_caseD_3a:
  st::fn_00402ED7(static_cast<RecoveredRecordView_004E04A0_E5D04031 *>(this));
  return 0;
}

// 004E18E0 FUN_004e18e0
#line 4 "decomp/ST.exe/functions/004E18E0/decomp.c"
undefined4 __thiscall st::fn_004E18E0(void *this,int param_1)

{
  if (((STField<int>(this,0x4d8) == param_1) && (STField<int>(this,0x4d0) == 1)) &&
     (STField<int>(this,0x4e4) != 0)) {
    STField<undefined4>(this,0x4e4) = 0;
  }
  return 0;
}

// 004E1930 FUN_004e1930
#line 4 "decomp/ST.exe/functions/004E1930/decomp.c"
int __thiscall st::fn_004E1930(void *this,int *param_1,int param_2)

{
  int iVar1;
  AiFltClassTy *this_00;
  byte bVar2;
  STResourceC *this_01;
  STGroupBoatC *pSVar3;
  int local_EAX_269;
  int uVar3;
  STMessage local_24;

  if (STField<int>(this,0x4d4) == 0) {
    param_2 = 0;
    *param_1 = 0;
  }
  else {
    *param_1 = STField<int>(this,0x4dc);
    iVar1 = STField<int>(this,0x4e0);
    if (iVar1 < param_2) {
      param_2 = iVar1;
    }
    STField<int>(this,0x4e0) = iVar1 - param_2;
    /* ST_CALLSITE[004E1986]: CALL 0x00405e48; direct=00405E48 thunk_FUN_004d85e0; [STCallResultViewApplier] readability_validated; exact direct-call result=pointer:/STResourceC; signature=__stdcall;pointer:/STResourceC;/int;/int;/int */
    this_01 = st::pointer_boundary_cast<STResourceC *>(st::fn_00405E48(STField<int>(this,0x5b0),STField<int>(this,0x5b4),
                                 STField<int>(this,0x5b8)));
    if (this_01 != nullptr) {
      /* ST_CALLSITE[004E199A]: CALL 0x00402973; direct=00402973 STResourceC::SetResource */
      st::fn_00402973(this_01,STField<int>(this,0x4e0),1);
    }
    if ((STField<int>(this,0x4e0) == 0) && (param_2 != 0)) {
      STField<undefined4>(this,0x4d4) = 0;
      pSVar3 = st::fn_00405CF9(STField<char>(this,0x24),STField<ushort>(this,0x30));
      if ((pSVar3 != nullptr) &&
         (this_00 = pSVar3->field_001C, this_00 != nullptr)) {
        local_24.arg1 = STField<STMessageArg>(this,0x18);
        local_24.arg0.words.high = STField<word>(this,0x32);
        local_24.id = MESS_AIFLTCLASSTY_5D99;
        local_24.arg0.words.low = 1;
        /* ST_CALLSITE[004E19FF]: CALL dword ptr [EDX]; [STIndirectCallsiteApplier] exact slot 0x0; mode=structural-presentation; signature=__thiscall;/int;pointer:/AiFltClassTy;pointer:/SubmarineTitans/Recovered/STMessage */
        this_00->GetMessage(&local_24);
      }
      if (STField<uint>(this,0x24) == (uint)*(byte *)(STField<int>(this,0x10) + 0x112d)) {
        iVar1 = STField<int>(this,0x5ac);
        if ((iVar1 == 0x39) || (iVar1 == 0x5e)) {
          /* ST_CALLSITE[004E1A96]: CALL 0x004049b7; direct=004049B7 LookupRecordByte */
          uVar3 = st::fn_004049B7(STField<char>(this,0x23d));
          uVar3 = (int)(byte)uVar3;
          if (uVar3 == 1) {
            /* ST_CALLSITE[004E1AF0]: CALL dword ptr [EDX + 0x90]; [STIndirectCallsiteApplier] exact slot 0x90; mode=structural-presentation; signature=__thiscall;/void;pointer:/void;/undefined4;/undefined4 */
            STStructuralVirtualCall<void>(this, 0x90, 4, 0x21e);
            return param_2;
          }
          if (uVar3 == 2) {
            /* ST_CALLSITE[004E1AD4]: CALL dword ptr [EAX + 0x90]; [STIndirectCallsiteApplier] exact slot 0x90; mode=structural-presentation; signature=__thiscall;/void;pointer:/void;/undefined4;/undefined4 */
            STStructuralVirtualCall<void>(this, 0x90, 4, 0x2e4);
            return param_2;
          }
          if (uVar3 == 3) {
            /* ST_CALLSITE[004E1AB8]: CALL dword ptr [EDX + 0x90]; [STIndirectCallsiteApplier] exact slot 0x90; mode=structural-presentation; signature=__thiscall;/void;pointer:/void;/undefined4;/undefined4 */
            STStructuralVirtualCall<void>(this, 0x90, 4, 0x3a5);
            return param_2;
          }
        }
        else if (iVar1 == 0x4f) {
          /* ST_CALLSITE[004E1A3D]: CALL 0x004049b7; direct=004049B7 LookupRecordByte */
          local_EAX_269 = st::fn_004049B7(STField<char>(this,0x23d));
          local_EAX_269 = (int)(byte)local_EAX_269;
          if (local_EAX_269 == 1) {
            /* ST_CALLSITE[004E1A78]: CALL dword ptr [EAX + 0x90]; [STIndirectCallsiteApplier] exact slot 0x90; mode=structural-presentation; signature=__thiscall;/void;pointer:/void;/undefined4;/undefined4 */
            STStructuralVirtualCall<void>(this, 0x90, 4, 0x27c);
            return param_2;
          }
          if (local_EAX_269 == 2) {
            /* ST_CALLSITE[004E1A5C]: CALL dword ptr [EDX + 0x90]; [STIndirectCallsiteApplier] exact slot 0x90; mode=structural-presentation; signature=__thiscall;/void;pointer:/void;/undefined4;/undefined4 */
            STStructuralVirtualCall<void>(this, 0x90, 4, 0x34b);
            return param_2;
          }
        }
      }
    }
    else {
      switch(STField<undefined4>(this,0x5ac)) {
      case 0x39:
        iVar1 = *(int *)this;
        /* ST_CALLSITE[004E1B4D]: CALL 0x004049b7; direct=004049B7 LookupRecordByte */
        bVar2 = st::fn_004049B7(STField<char>(this,0x23d));
        /* ST_CALLSITE[004E1B64]: CALL dword ptr [EBX + 0x90]; [STIndirectCallsiteApplier] exact slot 0x90; mode=structural-presentation; signature=__thiscall;/void;pointer:/void;/undefined4;/undefined4 */
        /* ST_PSEUDO[raw_indirect_call]: expected typed vtable or function-table callback call with the machine-proven calling convention */
        (**(code **)(iVar1 + 0x90))(3,(-(uint)(bVar2 != 2) & 0xffffff3a) + 0x2ea);
        return param_2;
      case 0x3b:
        iVar1 = *(int *)this;
        /* ST_CALLSITE[004E1BD7]: CALL 0x004049b7; direct=004049B7 LookupRecordByte */
        bVar2 = st::fn_004049B7(STField<char>(this,0x23d));
        /* ST_CALLSITE[004E1BEE]: CALL dword ptr [EBX + 0x90]; [STIndirectCallsiteApplier] exact slot 0x90; mode=structural-presentation; signature=__thiscall;/void;pointer:/void;/undefined4;/undefined4 */
        /* ST_PSEUDO[raw_indirect_call]: expected typed vtable or function-table callback call with the machine-proven calling convention */
        (**(code **)(iVar1 + 0x90))(3,(-(uint)(bVar2 != 2) & 0xffffff3a) + 0x2f7);
        return param_2;
      case 0x4f:
        iVar1 = *(int *)this;
        /* ST_CALLSITE[004E1B84]: CALL 0x004049b7; direct=004049B7 LookupRecordByte */
        bVar2 = st::fn_004049B7(STField<char>(this,0x23d));
        /* ST_CALLSITE[004E1B9B]: CALL dword ptr [EBX + 0x90]; [STIndirectCallsiteApplier] exact slot 0x90; mode=structural-presentation; signature=__thiscall;/void;pointer:/void;/undefined4;/undefined4 */
        /* ST_PSEUDO[raw_indirect_call]: expected typed vtable or function-table callback call with the machine-proven calling convention */
        (**(code **)(iVar1 + 0x90))(3,(-(uint)(bVar2 != 2) & 0xffffff32) + 0x350);
        return param_2;
      case 0x52:
        iVar1 = *(int *)this;
        /* ST_CALLSITE[004E1C0E]: CALL 0x004049b7; direct=004049B7 LookupRecordByte */
        bVar2 = st::fn_004049B7(STField<char>(this,0x23d));
        /* ST_CALLSITE[004E1C25]: CALL dword ptr [EBX + 0x90]; [STIndirectCallsiteApplier] exact slot 0x90; mode=structural-presentation; signature=__thiscall;/void;pointer:/void;/undefined4;/undefined4 */
        /* ST_PSEUDO[raw_indirect_call]: expected typed vtable or function-table callback call with the machine-proven calling convention */
        (**(code **)(iVar1 + 0x90))(3,(-(uint)(bVar2 != 2) & 0xffffff3b) + 0x35d);
        return param_2;
      case 0x5e:
        /* ST_CALLSITE[004E1B2D]: CALL dword ptr [EDX + 0x90]; [STIndirectCallsiteApplier] exact slot 0x90; mode=structural-presentation; signature=__thiscall;/void;pointer:/void;/undefined4;/undefined4 */
        STStructuralVirtualCall<void>(this, 0x90, 3, 0x3ab);
        return param_2;
      case 0x60:
        /* ST_CALLSITE[004E1BB7]: CALL dword ptr [EDX + 0x90]; [STIndirectCallsiteApplier] exact slot 0x90; mode=structural-presentation; signature=__thiscall;/void;pointer:/void;/undefined4;/undefined4 */
        STStructuralVirtualCall<void>(this, 0x90, 3, 0x3ba);
        return param_2;
      }
    }
  }
  return param_2;
}

// 004E1D70 FUN_004e1d70
#line 4 "decomp/ST.exe/functions/004E1D70/decomp.c"
/* [STReturnSemanticsApplier] ignored_eax_void.
   Evidence: all observed direct callers ignore the return register (ignored=6, used=0), and
   decompilation contains no value return */

void __thiscall st::fn_004E1D70(void *this,int param_1,int param_2)

{
  STField<int>(this,0x4dc) = param_1;
  if (param_1 == 0xdc) {
    st::fn_00404336(STField<char>(this,0x24),param_2);
  }
  else if (param_1 == 0xdd) {
    st::fn_00404412(STField<char>(this,0x24),param_2);
  }
  else if (param_1 == 0xde) {
    st::fn_004055E7(STField<char>(this,0x24),param_2);
  }
  st::fn_004028F6(STField<char>(this,0x24));
  if (STField<uint>(this,0x24) == (uint)*(byte *)(STField<int>(this,0x10) + 0x112d)) {
    /* ST_CALLSITE[004E1DF1]: CALL 0x00404b8d; direct=00404B8D STAllPlayersC::sub_004D8B70 */
    st::fn_00404B8D(g_allPlayers_007FA174,(char)STField<uint>(this,0x24));
  }
  return;
}

// 004E1E30 FUN_004e1e30
#line 4 "decomp/ST.exe/functions/004E1E30/decomp.c"
undefined4 __fastcall st::fn_004E1E30(RecoveredRecord_004E1E30_8F12AB21 *param_1)

{

  memset(&param_1->field_0x4d0, 0, 0x50); /* compiler bulk-zero initialization */
  param_1->field_0520 = 0;
  param_1->field_0524 = g_playSystem_00802A38->field_00E4;
  return 0;
}

// 004E1EB0 FUN_004e1eb0
#line 4 "decomp/ST.exe/functions/004E1EB0/decomp.c"
/* [STPrototypeApplier] Propagated return.
   Evidence: 004E1EB0 returns stored into /STBoatC+0x568 @ 0046F71D | 004E1EB0 returns stored into
   /STBoatC+0x568 @ 0046FB36 | 004E1EB0 returns stored into /STBoatC+0x568 @ 0046FCCD */

int __thiscall st::fn_004E1EB0(void *this,int param_1,int param_2,int param_3)

{
  int iVar1;
  int iVar2;
  int iVar3;

  iVar2 = -1;
  iVar3 = -1;
  if (STField<int>(this,0x4d0) == 0) {
    iVar2 = 0;
    iVar3 = st::fn_006AADD0(param_1,param_2,param_3,(int)STField<short>(this,0x41),
                         STField<short>(this,0x43) + -100,(int)STField<short>(this,0x45));
  }
  if (STField<int>(this,0x4f8) != 0) {
    return iVar2;
  }
  if ((-1 < iVar3) &&
     (iVar1 = st::fn_006AADD0(param_1,param_2,param_3,(int)STField<short>(this,0x41),
                           STField<short>(this,0x43) + 100,(int)STField<short>(this,0x45)),
     iVar3 <= iVar1)) {
    return iVar2;
  }
  return 1;
}

// 004E1F70 FUN_004e1f70
#line 4 "decomp/ST.exe/functions/004E1F70/decomp.c"
/* [STAbiConsistencyApplier] full_eax_return: return=/int Evidence: all observed callers consume
   full EAX (2), none consume AL/AX, and every RET path defines full EAX; sites=004E1FB0 @ 004E1FC9
   -> TEST TEST EAX,EAX | 004E22F0 @ 004E22FB -> TEST TEST EAX,EAX */

int __thiscall st::fn_004E1F70(void *this,int param_1)

{
  /* ST_PSEUDO[raw_pointer_offset]: candidate structure field after proof; otherwise retain buffer arithmetic */
  return st::storage_bit_cast<uint>(static_cast<uint32_t>(*(int *)((int)this + param_1 * 0x28 + 0x4d0) == 0));
}

// 004E1FB0 FUN_004e1fb0
#line 4 "decomp/ST.exe/functions/004E1FB0/decomp.c"
/* [STPrototypeApplier] Propagated parameter 2.
   Evidence: 0046F5C0 -> 004E1FB0 @ 0046FB71; /STBoatC+0x18 | 0046F5C0 -> 004E1FB0 @ 0046FD01;
   /STBoatC+0x18 */

int __thiscall st::fn_004E1FB0(void *this,int param_1,uint param_2)

{
  int iVar1;

  iVar1 = 0;
  if (STField<int>(this,0x245) == 0) {
    iVar1 = st::fn_00404DFE(this,param_1);
    if (iVar1 != 0) {
      *(uint *)((int)this + param_1 * 0x28 + 0x4d0) = param_2;
    }
  }
  return iVar1;
}

// 004E2000 FUN_004e2000
#line 4 "decomp/ST.exe/functions/004E2000/decomp.c"
/* [STAbiConsistencyApplier] full_eax_return: return=/int Evidence: all observed callers consume
   full EAX (1), none consume AL/AX, and every RET path defines full EAX; sites=0046F5C0 @ 0046FEDC
   -> XOR XOR EAX,EAX */

int __thiscall st::fn_004E2000(void *this,int param_1,int param_2)

{
  int *piVar1;
  bool bVar2;

  piVar1 = (int *)((int)this + param_1 * 0x28 + 0x4d0);
  bVar2 = *piVar1 == param_2;
  if (bVar2) {
    *piVar1 = 0;
  }
  return (uint)bVar2;
}

// 004E2040 FUN_004e2040
#line 4 "decomp/ST.exe/functions/004E2040/decomp.c"
undefined4 __fastcall st::fn_004E2040(RecoveredRecord_004E2040_DF20E090 *param_1)

{
  int iVar1;
  int *piVar2;
  int iVar3;
  int local_8;

  iVar3 = 0;
  local_8 = 0;
  piVar2 = reinterpret_cast<int *>(&param_1[0x21].field_0x1f);
  do {

    iVar1 = st::fn_00404A9D(param_1,iVar3);
    if (iVar1 != 0) {
      local_8 = local_8 + ((*piVar2 - piVar2[-1]) * *(int *)(&DAT_007e085c + piVar2[-3] * 4)) /
                          *piVar2;
    }
    iVar3 = iVar3 + 1;
    piVar2 = piVar2 + 10;
  } while (iVar3 < 2);
  /* ST_CALLSITE[004E209D]: CALL 0x0040497b; direct=0040497B STAllPlayersC::sub_004D76E0 */
  st::fn_0040497B
            (g_allPlayers_007FA174,param_1->field_0024,4,param_1->field_0018,0,0,local_8,0);
  return 0;
}

// 004E20D0 FUN_004e20d0
#line 4 "decomp/ST.exe/functions/004E20D0/decomp.c"
/* [STPrototypeApplier] Propagated parameter 3.
   Evidence: 0046F5C0 -> 004E20D0 @ 004706A7; /STBoatC+0x6f7 */

undefined4 __thiscall
st::fn_004E20D0(void *this,int param_1,int param_2,STBoatC_field_06F7State param_3,undefined4 param_4)

{
  uint uVar1;
  uVar1 = 0;
  /* ST_PSEUDO[raw_pointer_offset]: candidate structure field after proof; otherwise retain buffer arithmetic */
  if ((*(int *)((int)this + param_1 * 0x28 + 0x4d0) == param_2) &&
     (*(int *)((int)this + param_1 * 0x28 + 0x4d4) == 0)) {
    *(undefined4 *)((int)this + param_1 * 0x28 + 0x4d4) = 1;
    *(STBoatC_field_06F7State *)((int)this + (param_1 * 5 + 0x9b) * 8) = param_3;
    *(undefined4 *)((int)this + param_1 * 0x28 + 0x4e4) =
         *(undefined4 *)(&DAT_007dfbac + param_3 * 4);
    st::fn_004056D7(this,param_1,param_2,param_4);
    if (STField<int>(this,0x520) == 0) {
      STField<undefined4>(this,0x520) = 1;
      /* ST_CALLSITE[004E2145]: CALL 0x00402cf7; direct=00402CF7 TLOBaseTy::RotateSpr */
      st::fn_00402CF7(static_cast<TLOBaseTy *>(this),0);
    }
    uVar1 = 1;
  }
  return uVar1;
}

// 004E2190 FUN_004e2190
#line 4 "decomp/ST.exe/functions/004E2190/decomp.c"
/* [STPrototypeApplier] Propagated parameter 1.
   Evidence: 004E2190 -> 00490CA0 @ 004E21C7 | 004E2190 -> 006E62D0 @ 004E21BB */

undefined4 __thiscall st::fn_004E2190(void *this,int *param_1)

{
  RecoveredRecordView_005EFAE0_855D930D *pRVar1;
  int iVar2;

  /* ST_PSEUDO[raw_pointer_offset]: candidate structure field after proof; otherwise retain buffer arithmetic */
  pRVar1 = *(RecoveredRecordView_005EFAE0_855D930D **)((int)this + (int)param_1 * 0x28 + 0x4d0);
  /* ST_PSEUDO[raw_pointer_offset]: candidate structure field after proof; otherwise retain buffer arithmetic */
  if ((pRVar1 != nullptr) &&
     (*(int *)((int)this + (int)param_1 * 0x28 + 0x4d4) != 0)) {

    iVar2 = st::fn_006E62D0(g_playSystem_00802A38,pRVar1,reinterpret_cast<int *>(&param_1));
    if (iVar2 == 0) {
      st::fn_0040424B(reinterpret_cast<STBoatC *>(param_1));
    }
  }
  return 0;
}

// 004E2200 FUN_004e2200
#line 4 "decomp/ST.exe/functions/004E2200/decomp.c"
undefined4 __thiscall st::fn_004E2200(void *this,int param_1,int param_2,undefined4 param_3)

{
  uint uVar1;
  uVar1 = 0;
  /* ST_PSEUDO[raw_pointer_offset]: candidate structure field after proof; otherwise retain buffer arithmetic */
  if ((*(int *)((int)this + param_1 * 0x28 + 0x4d0) == param_2) &&
     (*(int *)((int)this + param_1 * 0x28 + 0x4d4) != 0)) {
    *(undefined4 *)((int)this + param_1 * 0x28 + 0x4e0) = param_3;
    *(undefined4 *)((int)this + param_1 * 0x28 + 0x4dc) = param_3;
    *(uint *)((int)this + param_1 * 0x28 + 0x4e8) = g_playSystem_00802A38->field_00E4;
    *(undefined4 *)((int)this + param_1 * 0x28 + 0x4ec) = 0;
    *(undefined4 *)((int)this + param_1 * 0x28 + 0x4f0) = 0;
    *(undefined4 *)((int)this + param_1 * 0x28 + 0x4f4) = 0;

    st::fn_0040498F(static_cast<RecoveredRecord_004E2040_DF20E090 *>(this));
    uVar1 = 1;
  }
  return uVar1;
}

// 004E22A0 FUN_004e22a0
#line 4 "decomp/ST.exe/functions/004E22A0/decomp.c"
undefined4 __thiscall st::fn_004E22A0(void *this,int param_1,int param_2)

{
  uint uVar1;
  uVar1 = 0;
  /* ST_PSEUDO[raw_pointer_offset]: candidate structure field after proof; otherwise retain buffer arithmetic */
  if ((*(int *)((int)this + param_1 * 0x28 + 0x4d0) == param_2) &&
     (*(int *)((int)this + param_1 * 0x28 + 0x4d4) != 0)) {
    *(undefined4 *)((int)this + param_1 * 0x28 + 0x4d4) = 0;
    uVar1 = 1;
  }
  return uVar1;
}

// 004E22F0 FUN_004e22f0
#line 4 "decomp/ST.exe/functions/004E22F0/decomp.c"
/* [STPrototypeApplier] Propagated return.
   Evidence: 004E22F0 returns zeroed full register at 004E231E @ 004E2322
   [STAbiConsistencyApplier] full_eax_return target=return:-1: return=/int Evidence: all observed
   callers consume full EAX (3), none consume AL/AX, and every RET path defines full EAX; generic
   void/unsized transport requires at least two callers; sites=004BEA70 @ 004C1197 -> read as EAX on
   every CFG path | 004BEA70 @ 004C11A4 -> read as EAX on every CFG path | 004E2040 @ 004E2057 ->
   read as EAX on every CFG path */

int __thiscall st::fn_004E22F0(void *this,int param_1)

{
  int iVar1;


  iVar1 = st::fn_00404DFE(this,param_1);
  /* ST_PSEUDO[raw_pointer_offset]: candidate structure field after proof; otherwise retain buffer arithmetic */
  if ((iVar1 == 0) && (*(int *)((int)this + param_1 * 0x28 + 0x4d4) != 0)) {
    return 1;
  }
  return 0;
}

// 004E2340 FUN_004e2340
#line 4 "decomp/ST.exe/functions/004E2340/decomp.c"
int __thiscall st::fn_004E2340(void *this,uint param_1,int param_2,undefined4 *param_3)

{
  int *piVar1;
  bool bVar2;
  uint uVar3;
  byte bVar4;
  int iVar5;
  int iVar6;
  int local_c;
  int local_8;

  uVar3 = param_1;
  iVar5 = -1;
  /* ST_PSEUDO[raw_pointer_offset]: candidate structure field after proof; otherwise retain buffer arithmetic */
  if ((*(int *)((int)this + param_1 * 0x28 + 0x4d0) == param_2) &&
     (*(int *)((int)this + param_1 * 0x28 + 0x4d4) != 0)) {
    iVar5 = param_1 * 5 + 0x9b;
    piVar1 = (int *)((int)this + iVar5 * 8);
    iVar5 = *(int *)(&DAT_007e091c + *(int *)((int)this + iVar5 * 8) * 4) / 100;
    /* ST_CALLSITE[004E23A5]: CALL dword ptr [EDX + 0x2c]; [STIndirectCallsiteApplier] exact slot 0x2C; mode=structural-presentation; signature=__thiscall;/undefined4;pointer:/void */
    iVar6 = STStructuralVirtualCall<undefined4>(this, 0x2C);

    iVar6 = st::fn_00402897(STField<char>(this,0x24),iVar6);
    if ((iVar6 != 0) &&
       /* ST_CALLSITE[004E23CA]: CALL 0x00402c98; direct=00402C98 STAllPlayersC::sub_004B79C0 */
       ((iVar6 = st::fn_00402C98
                           (g_allPlayers_007FA174,STField<char>(this,0x24),
                            STField<int>(this,0x18)), iVar6 == 0 &&
        (iVar5 = iVar5 * 4, g_sndUnderAttMeneg_00811798 != nullptr)))) {
      /* ST_CALLSITE[004E23E6]: CALL 0x00402af4; direct=00402AF4 SndUnderAttMenegC::sub_00621580 */
      st::fn_00402AF4(g_sndUnderAttMeneg_00811798,STField<byte *>(this,0x24),5);
    }
    /* ST_PSEUDO[raw_pointer_offset]: candidate structure field after proof; otherwise retain buffer arithmetic */
    iVar6 = *(int *)((int)this + param_1 * 0x28 + 0x4e8);
    if (st::storage_bit_cast<uint>(static_cast<uint32_t>(iVar6 + iVar5)) <= g_playSystem_00802A38->field_00E4) {
      /* ST_PSEUDO[stack_slot_reuse,raw_pointer_offset]: compiler reused a dead incoming argument slot; split the post-write lifetime into a local variable; candidate structure field after proof; otherwise retain buffer arithmetic */
      param_1 = ((g_playSystem_00802A38->field_00E4 - iVar6) *
                *(int *)((int)this + param_1 * 0x28 + 0x4e4)) /
                *(uint *)(&DAT_007e091c + *piVar1 * 4);
      /* ST_CALLSITE[004E2428]: CALL dword ptr [EDX + 0x2c]; [STIndirectCallsiteApplier] exact slot 0x2C; mode=structural-presentation; signature=__thiscall;/undefined4;pointer:/void */
      iVar5 = STStructuralVirtualCall<undefined4>(this, 0x2C);

      iVar5 = st::fn_00402897(STField<char>(this,0x24),iVar5);
      if ((iVar5 != 0) &&
         /* ST_CALLSITE[004E244D]: CALL 0x00402c98; direct=00402C98 STAllPlayersC::sub_004B79C0 */
         (iVar5 = st::fn_00402C98
                            (g_allPlayers_007FA174,STField<char>(this,0x24),
                             STField<int>(this,0x18)), iVar5 == 0)) {
        param_1 = STSignedDiv4(param_1);
        if (param_1 == 0) {
          param_1 = 1;
        }
        if (g_sndUnderAttMeneg_00811798 != nullptr) {
          /* ST_CALLSITE[004E247D]: CALL 0x00402af4; direct=00402AF4 SndUnderAttMenegC::sub_00621580 */
          st::fn_00402AF4
                    (g_sndUnderAttMeneg_00811798,STField<byte *>(this,0x24),5);
        }
      }
      iVar5 = *(int *)((int)this + uVar3 * 0x28 + 0x4e0);
      iVar6 = *(int *)((int)this + uVar3 * 0x28 + 0x4e4);
      if (iVar6 < st::storage_bit_cast<int>(static_cast<uint32_t>(iVar5 + param_1))) {
        param_1 = iVar6 - iVar5;
      }
      do {
        local_8 = 0;
        local_c = 0;
        iVar5 = *(int *)(&DAT_007e085c + *piVar1 * 4);
        auto param_2_after_write = st::storage_bit_cast<int>(static_cast<uint32_t>(iVar5 * param_1)) / iVar6; /* compiler stack-slot lifetime split */
        iVar5 = iVar5 - (iVar5 * *(int *)((int)this + uVar3 * 0x28 + 0x4dc)) / iVar6;
        iVar6 = *(int *)((int)this + uVar3 * 0x28 + 0x4ec);
        if ((0 < iVar6) && (local_8 = -iVar6, local_8 < 0)) {
          local_8 = 0;
        }
        iVar6 = *(int *)((int)this + uVar3 * 0x28 + 0x4f0);
        if ((0 < iVar6) && (local_c = -iVar6, local_c < 0)) {
          local_c = 0;
        }
        iVar6 = *(int *)((int)this + uVar3 * 0x28 + 0x4f4);
        if ((iVar5 < iVar6 + param_2_after_write) && (param_2_after_write = iVar5 - iVar6, param_2_after_write < 0)) {
          param_2_after_write = 0;
        }
        if ((((local_8 == 0) ||

             (iVar5 = st::fn_00405DFD(STField<char>(this,0x24),4), local_8 <= iVar5)) &&
            ((local_c == 0 ||

             (iVar5 = st::fn_00405E5C(STField<char>(this,0x24),4), local_c <= iVar5)))) &&
           ((param_2_after_write == 0 ||

            (iVar5 = st::fn_004023AB(STField<char>(this,0x24),4), param_2_after_write <= iVar5)))) {
          if (local_8 != 0) {
            *(int *)((int)this + uVar3 * 0x28 + 0x4ec) =
                 *(int *)((int)this + uVar3 * 0x28 + 0x4ec) + local_8;

            st::fn_00402AF9(STField<char>(this,0x24),4,STField<int>(this,0x18),local_8);
          }
          if (local_c != 0) {
            *(int *)((int)this + uVar3 * 0x28 + 0x4f0) =
                 *(int *)((int)this + uVar3 * 0x28 + 0x4f0) + local_c;

            st::fn_00402C0C(STField<char>(this,0x24),4,STField<int>(this,0x18),local_c);
          }
          if (param_2_after_write != 0) {
            *(int *)((int)this + uVar3 * 0x28 + 0x4f4) =
                 *(int *)((int)this + uVar3 * 0x28 + 0x4f4) + param_2_after_write;

            st::fn_00402793(STField<char>(this,0x24),4,STField<int>(this,0x18),param_2_after_write);
          }
          *(uint *)((int)this + uVar3 * 0x28 + 0x4e0) =
               *(int *)((int)this + uVar3 * 0x28 + 0x4e0) + param_1;
          if ((param_3 != nullptr) &&
             (*param_3 = 0,
             *(int *)((int)this + uVar3 * 0x28 + 0x4e4) <=
             *(int *)((int)this + uVar3 * 0x28 + 0x4e0))) {
            *param_3 = 1;
          }
          if (STField<uint>(this,0x24) == (uint)*(byte *)(STField<int>(this,0x10) + 0x112d)) {
            /* ST_CALLSITE[004E2660]: CALL 0x00404b8d; direct=00404B8D STAllPlayersC::sub_004D8B70 */
            st::fn_00404B8D(g_allPlayers_007FA174,(char)STField<uint>(this,0x24));
          }
          break;
        }
        iVar6 = *(int *)((int)this + uVar3 * 0x28 + 0x4e4);
        bVar2 = iVar6 / 100 < (int)param_1;
        param_1 = iVar6 / 100;
      } while (bVar2);
      *(uint *)((int)this + uVar3 * 0x28 + 0x4e8) = g_playSystem_00802A38->field_00E4;
      if (STField<int>(this,0x524) + 0x19U < g_playSystem_00802A38->field_00E4) {
        STField<uint>(this,0x524) = g_playSystem_00802A38->field_00E4;
        /* ST_CALLSITE[004E26A2]: CALL 0x004049b7; direct=004049B7 LookupRecordByte */
        bVar4 = st::fn_004049B7(STField<char>(this,0x23d));
        if (bVar4 == 2) {
          /* ST_CALLSITE[004E26B6]: CALL dword ptr [EAX + 0x90]; [STIndirectCallsiteApplier] exact slot 0x90; mode=structural-presentation; signature=__thiscall;/void;pointer:/void;/undefined4;/undefined4 */
          STStructuralVirtualCall<void>(this, 0x90, 3, 0x2c8);
          return *(int *)((int)this + uVar3 * 0x28 + 0x4e0);
        }
        /* ST_CALLSITE[004E26D6]: CALL dword ptr [EDX + 0x90]; [STIndirectCallsiteApplier] exact slot 0x90; mode=structural-presentation; signature=__thiscall;/void;pointer:/void;/undefined4;/undefined4 */
        STStructuralVirtualCall<void>(this, 0x90, 3, 0x200);
      }
    }
    iVar5 = *(int *)((int)this + uVar3 * 0x28 + 0x4e0);
  }
  return iVar5;
}

// 004E27E0 FUN_004e27e0
#line 4 "decomp/ST.exe/functions/004E27E0/decomp.c"
undefined4 __fastcall st::fn_004E27E0(TLOBaseTy *param_1)

{
  int iVar1_mg0;
  int iVar1;
  int iVar2;
  TLOBaseTy_field_04D0State *pTVar3;
  STGameObjC *local_8;

  local_8 = reinterpret_cast<STGameObjC *>(param_1);
  if (g_playSystem_00802A38->field_00E4 % 0x4b == 0) {
    pTVar3 = &param_1->field_04D0;
    iVar2 = 2;
    do {
      if (((RecoveredRecordView_005EFAE0_855D930D *)*pTVar3 !=
           nullptr) &&

         ((iVar1_mg0 = st::fn_006E62D0
                                 (g_playSystem_00802A38,
                                  (RecoveredRecordView_005EFAE0_855D930D *)*pTVar3,reinterpret_cast<int *>(&local_8)),
          /* ST_CALLSITE[004E2829]: CALL 0x00402edc; direct=00402EDC STGameObjC::sub_0045FF10 */
          iVar1_mg0 != 0 || (iVar1 = st::fn_00402EDC(local_8), iVar1 != 4)))) {
        *pTVar3 = CASE_0;
      }
      pTVar3 = pTVar3 + 10;
      iVar2 = iVar2 + -1;
    } while (iVar2 != 0);
  }
  if ((((param_1->field_04E0[0x10] != 0) &&

       (iVar2 = st::fn_004042AF(&param_1->field_01D5,'\f'),
       iVar2 == param_1->field_01F5->field_01C4)) && (param_1->field_04D0 == CASE_0)) &&
     (param_1->field_04E0[6] == 0)) {
    param_1->field_04E0[0x10] = 0;
    /* ST_CALLSITE[004E2888]: CALL 0x00402cf7; direct=00402CF7 TLOBaseTy::RotateSpr */
    st::fn_00402CF7(param_1,0);
  }
  return 0;
}

// 004E28D0 FUN_004e28d0
#line 4 "decomp/ST.exe/functions/004E28D0/decomp.c"
/* [STAbiConsistencyApplier] machine_parameter_pointer_role target=parameter:0: parameter=/void *32
   Evidence: generic machine-word parameter reaches only unscaled address bases: direct_reads=1,
   pointer_dereferences=3, scalar_uses=0; sites=004E28D7 dereference: MOV EAX,dword ptr [ESI + 0x24]
   | 004E2900 dereference: MOV ECX,dword ptr [ESI + 0x24] | 004E291B dereference: MOV ESI,dword ptr
   [ESI + 0x24] */

undefined4 __fastcall st::fn_004E28D0(RecoveredRecord_004E28D0_27E8535E *param_1)

{
  DArrayTy *pDVar1;
  RecoveredRecord_004E28D0_27E8535E *local_8;

  if (g_packedRecords_A62x8[param_1->field_0024].field1969_0x9da == nullptr) {
    local_8 = param_1;
    pDVar1 = st::fn_006AE290(nullptr,10,4,10);
    g_packedRecords_A62x8[param_1->field_0024].field1969_0x9da = pDVar1;
  }
  local_8 = param_1;

  st::fn_006AE1C0
            (g_packedRecords_A62x8[param_1->field_0024].field1969_0x9da,&local_8);
  return 0;
}

// 004E2970 FUN_004e2970
#line 4 "decomp/ST.exe/functions/004E2970/decomp.c"
/* [STPrototypeApplier] Propagated parameter 0.
   Evidence: 004B9A40 -> 004E2970 @ 004B9AD0; TLOBaseTy::sub_004B9A40 this; stable alias ESI */

undefined4 __fastcall st::fn_004E2970(TLOBaseTy *param_1)

{
  DArrayTy *array;
  uint index;
  TLOBaseTy *local_8;

  array = g_packedRecords_A62x8[(int)param_1->field_0024].field1969_0x9da;
  local_8 = param_1;
  if (array != nullptr) {
    index = 0;
    if (0 < (int)array->count) {
      do {

        st::fn_006ACC70(array,index,&local_8);
        if (local_8 == param_1) {

          st::fn_006B0C70(g_packedRecords_A62x8[(int)param_1->field_0024].field1969_0x9da,index);
          break;
        }
        index = index + 1;
        array = g_packedRecords_A62x8[(int)param_1->field_0024].field1969_0x9da;
      } while ((int)index < (int)array->count);
    }
    if ((g_packedRecords_A62x8[(int)param_1->field_0024].field1969_0x9da)->count == 0) {
      st::fn_006AE110(g_packedRecords_A62x8[(int)param_1->field_0024].field1969_0x9da);
      g_packedRecords_A62x8[(int)param_1->field_0024].field1969_0x9da = nullptr;
    }
  }

  st::fn_00404390((int)param_1->field_0024);
  return 0;
}

// 004E2A90 FUN_004e2a90
#line 4 "decomp/ST.exe/functions/004E2A90/decomp.c"
undefined4 __fastcall st::fn_004E2A90(RecoveredRecord_004E2A90_CF6CF081 *param_1)

{
  param_1->field_04D0 = 0;
  return 0;
}

// 004E2AB0 FUN_004e2ab0
#line 4 "decomp/ST.exe/functions/004E2AB0/decomp.c"
/* [STPrototypeApplier] Propagated return.
   Evidence: 004E2AB0 returns zeroed full register at 004E2AB5 @ 004E2AB7 */

uint __fastcall st::fn_004E2AB0(int param_1)

{
  /* ST_CALLSITE[004E2AB0]: CALL 0x00403481; direct=00403481 TLOBaseTy::sub_004E3120 */
  st::fn_00403481(st::storage_bit_cast<TLOBaseTy *>(param_1));
  return 0;
}

// 004E3790 FUN_004e3790
#line 4 "decomp/ST.exe/functions/004E3790/decomp.c"
int __thiscall st::fn_004E3790(void *this,uint param_1,int param_2,int param_3)

{
  int iVar1;
  int iVar2;

  /* ST_CALLSITE[004E37A6]: CALL 0x00405ace; direct=00405ACE TLOBaseTy::sub_004C7860 */
  iVar1 = st::fn_00405ACE(static_cast<TLOBaseTy *>(this),2,param_1,1,param_3,1);
  if (iVar1 != 0) {
    iVar2 = st::fn_0040186B(STField<int>(this,0x24),param_1);
    if (iVar2 != param_2 + -1) {
      return 0;
    }
  }
  return iVar1;
}

// 004E3800 FUN_004e3800
#line 4 "decomp/ST.exe/functions/004E3800/decomp.c"
int __thiscall st::fn_004E3800(void *this,int param_1,int param_2)

{
  int iVar1;
  int iVar2;

  /* ST_CALLSITE[004E3810]: CALL 0x00401b59; direct=00401B59 TLOBaseTy::sub_004C9370 */
  iVar1 = st::fn_00401B59(static_cast<TLOBaseTy *>(this),2,param_1,-1);
  if (iVar1 == 0) {
    if (STField<int>(this,0x361) != 2) {
      return 0;
    }
    if (STField<int>(this,0x369) != param_1) {
      return 0;
    }
    iVar1 = 1;
  }
  iVar2 = st::fn_0040186B(STField<int>(this,0x24),param_1);
  if (iVar2 == param_2 + -1) {
    return iVar1;
  }
  return 0;
}

// 004E3910 FUN_004e3910
#line 4 "decomp/ST.exe/functions/004E3910/decomp.c"
undefined4 __fastcall st::fn_004E3910(int *param_1)

{
  STT3DSprC *this;
  short sVar1;
  short sVar2;
  int iVar4;
  int iVar5;
  int iVar3;
  int local_EAX_930;
  uint uVar6;
  int iVar7;
  short sVar8;
  uint uVar9;
  int iVar10;
  STSharkC *pSVar11;
  char cVar12;
  short sVar13;
  STSharkC *local_20;
  int local_1c;
  int local_18;
  int *local_14;
  int local_10;
  int local_c;
  DArrayTy *local_8;

  if ((uint)param_1[0x13a] <= g_playSystem_00802A38->field_00E4) {
    uVar6 = param_1[7] * 0x41c64e6d + 0x3039;
    param_1[7] = uVar6;
    local_10 = 0;
    local_c = 0;
    param_1[0x13a] = (uVar6 >> 0x10) % 0x9e + 0x1d4 + g_playSystem_00802A38->field_00E4;
    local_14 = param_1;
    if (0 < param_1[0x139]) {
      do {
        iVar10 = local_c;
        if ((RecoveredRecordView_005EFAE0_855D930D *)param_1[local_c + 0x134] ==
            0) {
          local_c = iVar10;
          if (local_10 == 0) {
            local_10 = 1;
            local_8 = st::fn_006AE290(nullptr,10000,0xc,10);
            iVar10 = 0;
            uVar9 = STPiece<0,4>(g_worldGrid);
            if (0 < g_worldGrid.sizeY) {
              do {
                iVar4 = 0;
                if (0 < g_worldGrid.sizeZ) {
                  do {
                    sVar1 = (short)iVar10;
                    sVar13 = (short)iVar4;

                    iVar5 = st::fn_00404D3B(0,sVar1,sVar13);
                    if ((iVar5 != 0) &&
                       (((sVar2 = g_worldGrid.sizeX, sVar2 < 1 || (sVar1 < 0)) ||
                        (((g_worldGrid.sizeY <= sVar1 ||
                          (((sVar13 < 0 || (g_worldGrid.sizeZ <= sVar13)) ||
                           (g_worldGrid.cells
                            [(int)sVar1 * (int)sVar2 + (int)sVar13 * (int)g_worldGrid.planeStride].
                            objects[0] == nullptr)))) &&
                         ((((sVar1 < 0 || (g_worldGrid.sizeY <= sVar1)) || (sVar13 < 0)) ||
                          ((g_worldGrid.sizeZ <= sVar13 ||
                           (g_worldGrid.cells
                            [(int)sVar1 * (int)sVar2 + (int)sVar13 * (int)g_worldGrid.planeStride].
                            objects[1] == nullptr)))))))))) {
                      local_20 = nullptr;
                      local_1c = iVar10;
                      local_18 = iVar4;

                      st::fn_006AE1C0(local_8,&local_20);
                    }

                    iVar5 = st::fn_00404D3B(g_worldGrid.sizeX + -1,sVar1,sVar13);
                    if (iVar5 != 0) {
                      sVar2 = g_worldGrid.sizeX;
                      if (((short)(sVar2 + -1) < 0) ||
                         ((((((sVar2 <= (short)(sVar2 + -1) || (sVar1 < 0)) ||
                             (g_worldGrid.sizeY <= sVar1)) ||
                            ((sVar13 < 0 || (g_worldGrid.sizeZ <= sVar13)))) ||
                           (g_worldGrid.cells
                            [(int)sVar1 * (int)sVar2 + (int)sVar13 * (int)g_worldGrid.planeStride +
                             (short)(sVar2 + -1)].objects[0] == nullptr)) &&
                          (((((short)(sVar2 + -1) < 0 || (sVar2 <= (short)(sVar2 + -1))) ||
                            ((sVar1 < 0 ||
                             (((g_worldGrid.sizeY <= sVar1 || (sVar13 < 0)) ||
                              (g_worldGrid.sizeZ <= sVar13)))))) ||
                           (g_worldGrid.cells
                            [(int)sVar1 * (int)sVar2 + (int)sVar13 * (int)g_worldGrid.planeStride +
                             (short)(sVar2 + -1)].objects[1] == nullptr)))))) {
                        local_20 = (STSharkC *)(sVar2 + -1);
                        local_1c = iVar10;
                        local_18 = iVar4;

                        st::fn_006AE1C0(local_8,&local_20);
                      }
                    }
                    iVar4 = iVar4 + 1;
                    uVar9 = STPiece<0,4>(g_worldGrid);
                    param_1 = local_14;
                  } while (iVar4 < g_worldGrid.sizeZ);
                }
                iVar10 = iVar10 + 1;
              } while (iVar10 < g_worldGrid.sizeY);
            }
            pSVar11 = nullptr;
            sVar1 = g_worldGrid.sizeZ;
            if (0 < (short)uVar9) {
              do {
                iVar10 = 0;
                if (0 < sVar1) {
                  do {
                    sVar1 = (short)pSVar11;
                    sVar13 = (short)iVar10;

                    iVar3 = st::fn_00404D3B(sVar1,0,sVar13);
                    if (iVar3 != 0) {
                      if (((((sVar1 < 0) || (g_worldGrid.sizeX <= sVar1)) ||
                           ((g_worldGrid.sizeY < 1 ||
                            ((sVar13 < 0 || (g_worldGrid.sizeZ <= sVar13)))))) ||
                          (g_worldGrid.cells
                           [(int)sVar13 * (int)g_worldGrid.planeStride + (int)sVar1].objects[0] ==
                           nullptr)) &&
                         (((((sVar1 < 0 || (g_worldGrid.sizeX <= sVar1)) || (g_worldGrid.sizeY < 1))
                           || ((sVar13 < 0 || (g_worldGrid.sizeZ <= sVar13)))) ||
                          (g_worldGrid.cells
                           [(int)sVar13 * (int)g_worldGrid.planeStride + (int)sVar1].objects[1] ==
                           nullptr)))) {
                        local_1c = 0;
                        local_20 = pSVar11;
                        local_18 = iVar10;

                        st::fn_006AE1C0(local_8,&local_20);
                      }
                    }

                    local_EAX_930 = st::fn_00404D3B(sVar1,g_worldGrid.sizeY + -1,sVar13);
                    if (local_EAX_930 != 0) {
                      sVar2 = g_worldGrid.sizeY + -1;
                      sVar8 = g_worldGrid.sizeX;
                      if ((((sVar1 < 0) || (sVar8 <= sVar1)) ||
                          ((sVar2 < 0 ||
                           ((((g_worldGrid.sizeY <= sVar2 || (sVar13 < 0)) ||
                             (g_worldGrid.sizeZ <= sVar13)) ||
                            (g_worldGrid.cells
                             [(int)sVar13 * (int)g_worldGrid.planeStride + (int)sVar8 * (int)sVar2 +
                              (int)sVar1].objects[0] == nullptr)))))) &&
                         (((sVar1 < 0 || (sVar8 <= sVar1)) ||
                          ((sVar2 < 0 ||
                           (((g_worldGrid.sizeY <= sVar2 || (sVar13 < 0)) ||
                            ((g_worldGrid.sizeZ <= sVar13 ||
                             (g_worldGrid.cells
                              [(int)sVar13 * (int)g_worldGrid.planeStride + (int)sVar2 * (int)sVar8
                               + (int)sVar1].objects[1] == nullptr)))))))))) {
                        local_1c = g_worldGrid.sizeY + -1;
                        local_20 = pSVar11;
                        local_18 = iVar10;

                        st::fn_006AE1C0(local_8,&local_20);
                      }
                    }
                    iVar10 = iVar10 + 1;
                    uVar9 = STPiece<0,4>(g_worldGrid);
                    param_1 = local_14;
                    sVar1 = g_worldGrid.sizeZ;
                  } while (iVar10 < g_worldGrid.sizeZ);
                }
                pSVar11 = (STSharkC *)((int)&pSVar11->vtable + 1);
              } while ((int)pSVar11 < (short)uVar9);
            }
            if (local_8->count != 0) {
              uVar6 = param_1[7] * 0x41c64e6d + 0x3039;
              param_1[7] = uVar6;

              st::fn_006ACC70(local_8,(uVar6 >> 0x10) % local_8->count,&local_20);
              iVar10 = param_1[0x16c] + -8;
              if (iVar10 < 0) {
                iVar10 = 0;
              }
              iVar4 = param_1[0x16c] + 8;
              if (g_worldGrid.sizeX <= iVar4) {
                iVar4 = g_worldGrid.sizeX + -1;
              }
              iVar5 = param_1[0x16d] + -8;
              if (iVar5 < 0) {
                iVar5 = 0;
              }
              iVar7 = param_1[0x16d] + 8;
              if (g_worldGrid.sizeY <= iVar7) {
                iVar7 = g_worldGrid.sizeY + -1;
              }
              /* ST_CALLSITE[004E3E46]: CALL 0x00401fd7; direct=00401FD7 STSharkC::CreateShark */
              iVar10 = st::fn_00401FD7
                                 (local_20,(int)local_20,local_1c,local_18,iVar10,iVar5,iVar4,iVar7,
                                  0,param_1[9]);
              this = (STT3DSprC *)((int)param_1 + 0x1d5);
              param_1[local_c + 0x134] = STField<int>(iVar10,0x18);
              cVar12 = '\0';
              /* ST_CALLSITE[004E3E67]: CALL 0x004022ac; direct=004022AC STT3DSprC::sub_004ACD30 */
              iVar10 = st::fn_004022AC(this,'\v');

              st::fn_00401EBA(this,0xb,0,iVar10,cVar12);
              /* ST_CALLSITE[004E3E7E]: CALL 0x00401064; direct=00401064 STT3DSprC::SetCurFase */
              st::fn_00401064(this,'\v',0);

              st::fn_004022D4(this,'\v');
              /* ST_CALLSITE[004E3E9D]: CALL 0x00405240; direct=00405240 STT3DSprC::StartShow */
              st::fn_00405240(this,0xb,g_playSystem_00802A38->field_00E4);
              /* ST_CALLSITE[004E3EAD]: CALL dword ptr [EAX + 0x90]; [STIndirectCallsiteApplier] exact slot 0x90; mode=structural-presentation; signature=__thiscall;/void;pointer:/void;/undefined4;/undefined4 */
              STStructuralVirtualCall<void>(param_1, 0x90, 3, 0x25d);
            }
            st::fn_006AE110(local_8);
          }
        }
        else {

          iVar4 = st::fn_006E62D0
                            (g_playSystem_00802A38,
                             (RecoveredRecordView_005EFAE0_855D930D *)param_1[local_c + 0x134],
                             nullptr);
          local_c = iVar10;
          if (iVar4 != 0) {
            param_1[iVar10 + 0x134] = 0;
          }
        }
        local_c = local_c + 1;
      } while (local_c < param_1[0x139]);
      return 0;
    }
  }
  return 0;
}

// 004E4070 FUN_004e4070
#line 4 "decomp/ST.exe/functions/004E4070/decomp.c"
undefined4 __stdcall st::fn_004E4070(void)

{
  return 0;
}

// 004E4090 FUN_004e4090
#line 4 "decomp/ST.exe/functions/004E4090/decomp.c"
undefined4 __stdcall st::fn_004E4090(int param_1)

{
  return g_packedRecords_A62x8[param_1].field1950_0x99a;
}

// 004E40C0 FUN_004e40c0
#line 1 "decomp/ST.exe/functions/004E40C0/decomp.c"

int __stdcall st::fn_004E40C0(int param_1)

{
  int iVar1;

  iVar1 = g_packedRecords_A62x8[param_1].field1950_0x99a + 1;
  g_packedRecords_A62x8[param_1].field1950_0x99a = iVar1;
  return iVar1;
}

// 004E4100 FUN_004e4100
#line 1 "decomp/ST.exe/functions/004E4100/decomp.c"

int __stdcall st::fn_004E4100(int param_1)

{
  int iVar1;

  iVar1 = g_packedRecords_A62x8[param_1].field1950_0x99a + -1;
  g_packedRecords_A62x8[param_1].field1950_0x99a = iVar1;
  return iVar1;
}

// 004E4140 FUN_004e4140
#line 1 "decomp/ST.exe/functions/004E4140/decomp.c"

/* [STAbiConsistencyApplier] full_eax_return target=return:-1: return=/int Evidence: all observed
   callers consume full EAX (3), none consume AL/AX, and every RET path defines full EAX; generic
   void/unsized transport requires at least two callers; sites=004BEA70 @ 004BEB90 -> read as EAX on
   every CFG path | 004D7270 @ 004D728C -> read as EAX on every CFG path | 004E4180 @ 004E4187 ->
   read as EAX on every CFG path */

int __stdcall st::fn_004E4140(int param_1)

{
  if (g_packedRecords_A62x8[param_1].field1969_0x9da != nullptr) {
    return (g_packedRecords_A62x8[param_1].field1969_0x9da)->count;
  }
  return 0;
}

// 004E4180 FUN_004e4180
#line 1 "decomp/ST.exe/functions/004E4180/decomp.c"

int __stdcall st::fn_004E4180(int param_1)

{
  int iVar1;


  iVar1 = st::fn_00405330(param_1);
  return iVar1 * 2000 + 1000;
}

// 004E41C0 FUN_004e41c0
#line 1 "decomp/ST.exe/functions/004E41C0/decomp.c"

/* [STPrototypeApplier] Propagated return.
   Evidence: 004E41C0 returns used as parameter 1 of MoneyTy::sub_0052BC30 @ 004D8C18
   [STAbiConsistencyApplier] full_eax_return target=return:-1: return=/int Evidence: all observed
   callers consume full EAX (29), none consume AL/AX, and every RET path defines full EAX; generic
   void/unsized transport requires at least two callers; sites=0044D320 @ 0044DB65 -> read as EAX on
   every CFG path | 0044D320 @ 0044DBF9 -> read as EAX on every CFG path | 0044D320 @ 0044DC77 ->
   read as EAX on every CFG path | 0044D320 @ 0044DD3B -> read as EAX on every CFG path | 0044D320 @
   0044DD94 -> read as EAX on every CFG path | 00486E20 @ 00487A89 -> read as EAX on every CFG path
   | 00486E20 @ 00487B8B -> read as EAX on every CFG path | 00486E20 @ 00487CF2 -> read as EAX on
   every CFG path | 00486E20 @ 00487E64 -> read as EAX on every CFG path | 00486E20 @ 00487F97 ->
   read as EAX on every CFG path | 00486E20 @ 00488083 -> read as EAX on every CFG path | 00486E20 @
   0048815D -> read as EAX on every CFG path | 004BEA70 @ 004C0DEE -> read as EAX on every CFG path
   | 004C84C0 @ 004C8A5E -> read as EAX on every CFG path | 004D6F70 @ 004D6F85 -> read as EAX on
   every CFG path | 004D6F70 @ 004D6F98 -> read as EAX on every CFG path | 004D8B70 @ 004D8BCB ->
   read as EAX on every CFG path | 004D8B70 @ 004D8C0C -> read as EAX on every CFG path | 004DA390 @
   004DA602 -> read as EAX on every CFG path | 004E0830 @ 004E0F54 -> read as EAX on every CFG path
   | 004E4270 @ 004E4286 -> read as EAX on every CFG path | 004E4270 @ 004E4299 -> read as EAX on
   every CFG path | 004E4270 @ 004E42B2 -> unknown: terminal before explicit accumulator kill |
   004E42E0 @ 004E42F6 -> read as EAX on every CFG path */

int __stdcall st::fn_004E41C0(int param_1)

{
  return g_packedRecords_A62x8[param_1].field1949_0x996;
}

// 004E41F0 FUN_004e41f0
#line 4 "decomp/ST.exe/functions/004E41F0/decomp.c"
/* [STReturnSemanticsApplier] ignored_eax_void.
   Evidence: all observed direct callers ignore the return register (ignored=2, used=0, unknown=0),
   and decompilation contains no value return */

void __stdcall st::fn_004E41F0(int param_1,undefined4 param_2)

{
  g_packedRecords_A62x8[param_1].field1949_0x996 = param_2;
  return;
}

// 004E4230 FUN_004e4230
#line 1 "decomp/ST.exe/functions/004E4230/decomp.c"

int __stdcall st::fn_004E4230(int param_1,int param_2)

{
  int iVar1;

  iVar1 = g_packedRecords_A62x8[param_1].field1949_0x996 + param_2;
  g_packedRecords_A62x8[param_1].field1949_0x996 = iVar1;
  return iVar1;
}

// 004E42E0 FUN_004e42e0
#line 1 "decomp/ST.exe/functions/004E42E0/decomp.c"

/* [STReturnSemanticsApplier] typed_machine_return.
   Evidence: every reachable RET carries one identical concrete 32-bit type from an exact typed
   global load or trusted call return; stores and tests preserve that EAX value; machine CFG audit:
   used=1, ignored=0, unknown=0 */

uint __stdcall st::fn_004E42E0(int param_1)

{
  int iVar1;
  int iVar2;
  uint uVar3;


  iVar1 = st::fn_00405D80(param_1);

  iVar2 = st::fn_004036A7(param_1);
  if (iVar1 < iVar2) {
    st::fn_00405024(param_1,iVar1);
  }

  uVar3 = st::fn_004036A7(param_1);
  return uVar3;
}

// 004E4330 FUN_004e4330
#line 1 "decomp/ST.exe/functions/004E4330/decomp.c"

int __stdcall st::fn_004E4330(int param_1,int param_2)

{
  uint *puVar1;
  int iVar2;

  puVar1 = &g_packedRecords_A62x8[param_1].field1949_0x996;
  iVar2 = g_packedRecords_A62x8[param_1].field1949_0x996 - param_2;
  *puVar1 = iVar2;
  if (iVar2 < 0) {
    *puVar1 = 0;
  }
  return *puVar1;
}

// 004E4380 FUN_004e4380
#line 1 "decomp/ST.exe/functions/004E4380/decomp.c"

int __stdcall st::fn_004E4380(int param_1,int param_2)

{
  int iVar1;

  iVar1 = g_packedRecords_A62x8[param_1].field1951_0x99e + param_2;
  g_packedRecords_A62x8[param_1].field1951_0x99e = iVar1;
  return iVar1;
}

// 004E43C0 FUN_004e43c0
#line 1 "decomp/ST.exe/functions/004E43C0/decomp.c"

int __stdcall st::fn_004E43C0(int param_1,int param_2)

{
  uint *puVar1;
  int iVar2;

  puVar1 = &g_packedRecords_A62x8[param_1].field1951_0x99e;
  iVar2 = g_packedRecords_A62x8[param_1].field1951_0x99e - param_2;
  *puVar1 = iVar2;
  if (iVar2 < 0) {
    *puVar1 = 0;
  }
  return *puVar1;
}

// 004E4410 FUN_004e4410
#line 1 "decomp/ST.exe/functions/004E4410/decomp.c"

/* [STPrototypeApplier] Propagated parameter 0.
   Evidence: 004DA390 -> 004E4410 @ 004DA59B; FUN_004da390 parameter param_2 | 004DA390 -> 004E4410
   @ 004DA786; FUN_004da390 parameter param_1 | 00677700 -> 004E4410 @ 0067774B; FUN_00677700
   parameter param_1
   [STAbiConsistencyApplier] full_eax_return target=return:-1: return=/int Evidence: all observed
   callers consume full EAX (5), none consume AL/AX, and every RET path defines full EAX; generic
   void/unsized transport requires at least two callers; sites=004DA390 @ 004DA59B -> read as EAX on
   every CFG path | 004DA390 @ 004DA786 -> read as EAX on every CFG path | 004EB6D0 @ 004EB728 ->
   read as EAX on every CFG path | 004EBAB0 @ 004EBB12 -> read as EAX on every CFG path | 00677700 @
   0067774B -> unknown: terminal before explicit accumulator kill | 0067A390 @ 0067AC4F -> read as
   EAX on every CFG path */

int __stdcall st::fn_004E4410(byte *param_1)

{
  return g_packedRecords_A62x8[(int)param_1].field1951_0x99e;
}

// 004E4440 FUN_004e4440
#line 4 "decomp/ST.exe/functions/004E4440/decomp.c"
void __stdcall st::fn_004E4440(int param_1,undefined4 param_2)

{
  g_packedRecords_A62x8[param_1].field1951_0x99e = param_2;
  return;
}

// 004E4480 FUN_004e4480
#line 4 "decomp/ST.exe/functions/004E4480/decomp.c"
/* [STAbiConsistencyApplier] machine_parameter_pointer_role target=parameter:0: parameter=/void *32
   Evidence: generic machine-word parameter reaches only unscaled address bases: direct_reads=1,
   pointer_dereferences=3, scalar_uses=0; sites=004E4487 dereference: MOV EAX,dword ptr [ESI + 0x24]
   | 004E44B0 dereference: MOV ECX,dword ptr [ESI + 0x24] | 004E44CB dereference: MOV ESI,dword ptr
   [ESI + 0x24] */

undefined4 __fastcall st::fn_004E4480(RecoveredRecord_004E4480_A040BC9C *param_1)

{
  DArrayTy *pDVar1;
  RecoveredRecord_004E4480_A040BC9C *local_8;

  if (g_packedRecords_A62x8[param_1->field_0024].field1968_0x9d6 == nullptr) {
    local_8 = param_1;
    pDVar1 = st::fn_006AE290(nullptr,10,4,10);
    g_packedRecords_A62x8[param_1->field_0024].field1968_0x9d6 = pDVar1;
  }
  local_8 = param_1;

  st::fn_006AE1C0
            (g_packedRecords_A62x8[param_1->field_0024].field1968_0x9d6,&local_8);
  return 0;
}

// 004E4520 FUN_004e4520
#line 4 "decomp/ST.exe/functions/004E4520/decomp.c"
/* [STPrototypeApplier] Propagated parameter 0.
   Evidence: 004B9A40 -> 004E4520 @ 004B9AC0; TLOBaseTy::sub_004B9A40 this; stable alias ESI */

undefined4 __fastcall st::fn_004E4520(TLOBaseTy *param_1)

{
  DArrayTy *array;
  uint index;
  TLOBaseTy *local_8;

  array = g_packedRecords_A62x8[(int)param_1->field_0024].field1968_0x9d6;
  if (array != nullptr) {
    index = 0;
    local_8 = param_1;
    if (0 < (int)array->count) {
      do {

        st::fn_006ACC70(array,index,&local_8);
        if (local_8 == param_1) {

          st::fn_006B0C70(g_packedRecords_A62x8[(int)param_1->field_0024].field1968_0x9d6,index);
          break;
        }
        index = index + 1;
        array = g_packedRecords_A62x8[(int)param_1->field_0024].field1968_0x9d6;
      } while ((int)index < (int)array->count);
    }
    if ((g_packedRecords_A62x8[(int)param_1->field_0024].field1968_0x9d6)->count == 0) {
      st::fn_006AE110(g_packedRecords_A62x8[(int)param_1->field_0024].field1968_0x9d6);
      g_packedRecords_A62x8[(int)param_1->field_0024].field1968_0x9d6 = nullptr;
    }
  }
  return 0;
}

// 004E4630 FUN_004e4630
#line 4 "decomp/ST.exe/functions/004E4630/decomp.c"
void __fastcall st::fn_004E4630(RecoveredRecordView_004E4630_2A1C6372 *param_1)

{
  param_1->field_04D4 = g_playSystem_00802A38->field_00E4;
  param_1->field_04D0 = 0;
  param_1->field_04D8 = 0;
  param_1->field_04DC = 0;
  return;
}

// 004E4670 FUN_004e4670
#line 4 "decomp/ST.exe/functions/004E4670/decomp.c"
/* [STAbiConsistencyApplier] machine_parameter_pointer_role target=parameter:0: parameter=/void *32
   Evidence: generic machine-word parameter reaches only unscaled address bases: direct_reads=1,
   pointer_dereferences=6, scalar_uses=0; sites=004E4673 dereference: MOV EAX,dword ptr [ESI +
   0x4d0] | 004E4684 dereference: MOV EAX,dword ptr [ESI + 0x24] | 004E468D dereference: MOV CL,byte
   ptr [ESI + 0x24] | 004E4690 dereference: MOV dword ptr [ESI + 0x4d0],0x0 | 004E46A6 dereference:
   MOV EDX,dword ptr [ESI + 0x10] | 004E46A9 dereference: MOV ECX,dword ptr [ESI + 0x24] */

undefined4 __fastcall st::fn_004E4670(void *param_1)

{
  if (STField<int>(param_1,0x4d0) != 0) {

    st::fn_00405E6B(STField<int>(param_1,0x24),STField<int>(param_1,0x4d0));
    STField<undefined4>(param_1,0x4d0) = 0;

    st::fn_004028F6(STField<char>(param_1,0x24));
    /* ST_PSEUDO[raw_pointer_offset]: candidate structure field after proof; otherwise retain buffer arithmetic */
    if (STField<uint>(param_1,0x24) == (uint)*(byte *)(STField<int>(param_1,0x10) + 0x112d)) {
      /* ST_CALLSITE[004E46BF]: CALL 0x00404b8d; direct=00404B8D STAllPlayersC::sub_004D8B70 */
      st::fn_00404B8D(g_allPlayers_007FA174,(char)STField<uint>(param_1,0x24));
    }
  }
  return 0;
}

// 004E46F0 FUN_004e46f0
#line 4 "decomp/ST.exe/functions/004E46F0/decomp.c"
undefined4 __fastcall st::fn_004E46F0(int *param_1)

{
  int iVar1;
  byte bVar2;
  AiFltClassTy *this;
  int iVar3;
  STGroupBoatC *pSVar4;
  uint uVar5;
  int iVar6;
  STMessage local_28;
  int local_8;

  if (param_1[0x135] + 0x19U <= g_playSystem_00802A38->field_00E4) {
    iVar6 = param_1[0x136];
    param_1[0x135] = g_playSystem_00802A38->field_00E4;
    local_8 = 0;
    do {
      iVar1 = iVar6 % 0x1d + -0xf + param_1[0x16c];
      iVar3 = iVar6 / 0x1d + -0xf + param_1[0x16d];
      if ((((-1 < iVar1) && (iVar1 < g_worldGrid.sizeX)) && (-1 < iVar3)) &&
         (iVar3 < g_worldGrid.sizeY)) {
        iVar3 = g_worldGrid.sizeX * iVar3 + DAT_007fa168;
        bVar2 = *(byte *)(iVar3 + iVar1);
        uVar5 = (uint)bVar2;
        if (uVar5 != 0) {
          if (9 < uVar5) {
            uVar5 = 10;
          }
          *(byte *)(iVar3 + iVar1) = bVar2 - (char)uVar5;
          iVar1 = param_1[0x134];
          local_8 = local_8 + uVar5;
          param_1[0x134] = iVar1 + uVar5;
          if (99 < st::storage_bit_cast<int>(static_cast<uint32_t>(iVar1 + uVar5))) {

            st::fn_00402C07(param_1);
          }
        }
      }
      iVar6 = iVar6 + 1;
      if (0x348 < iVar6) {
        iVar6 = 0;
      }
    } while ((iVar6 != param_1[0x136]) && (local_8 < 10));
    param_1[0x136] = iVar6;
    if ((local_8 == 0) && (param_1[0x137] == 0)) {
      /* ST_PSEUDO[raw_pointer_offset]: candidate structure field after proof; otherwise retain buffer arithmetic */
      if (param_1[9] == (uint)*(byte *)(param_1[4] + 0x112d)) {
        param_1[0x137] = 1;
        /* ST_PSEUDO[raw_pointer_offset]: candidate structure field after proof; otherwise retain buffer arithmetic */
        pSVar4 = st::fn_00405CF9((char)param_1[9],*(ushort *)(param_1 + 0xc));
        if ((pSVar4 != nullptr) &&
           (this = pSVar4->field_001C, this != nullptr)) {
          local_28.arg1 = *(STMessageArg *)(param_1 + 6);
          local_28.arg0.words.high = STField<word>(param_1,0x32);
          local_28.id = MESS_AIFLTCLASSTY_5D99;
          local_28.arg0.words.low = 1;
          /* ST_CALLSITE[004E4854]: CALL dword ptr [EDX]; [STIndirectCallsiteApplier] exact slot 0x0; mode=structural-presentation; signature=__thiscall;/int;pointer:/AiFltClassTy;pointer:/SubmarineTitans/Recovered/STMessage */
          this->GetMessage(&local_28);
        }
        /* ST_CALLSITE[004E4861]: CALL dword ptr [EDX + 0x90]; [STIndirectCallsiteApplier] exact slot 0x90; mode=structural-presentation; signature=__thiscall;/undefined4;pointer:/void;/undefined4;/undefined4 */
        STStructuralVirtualCall<undefined4>(param_1, 0x90, 4, 0x3cf);
      }
    }
  }
  return 0;
}

// 004E48D0 FUN_004e48d0
#line 4 "decomp/ST.exe/functions/004E48D0/decomp.c"
undefined4 __stdcall st::fn_004E48D0(void)

{
  return 0;
}

// 004E48F0 FUN_004e48f0
#line 4 "decomp/ST.exe/functions/004E48F0/decomp.c"
/* [STAbiConsistencyApplier] machine_parameter_pointer_role target=parameter:0: parameter=/void *32
   Evidence: generic machine-word parameter reaches only unscaled address bases: direct_reads=1,
   pointer_dereferences=3, scalar_uses=0; sites=004E48F7 dereference: MOV EAX,dword ptr [ESI + 0x24]
   | 004E4920 dereference: MOV ECX,dword ptr [ESI + 0x24] | 004E493B dereference: MOV ESI,dword ptr
   [ESI + 0x24] */

undefined4 __fastcall st::fn_004E48F0(RecoveredRecord_004E48F0_57009E81 *param_1)

{
  DArrayTy *pDVar1;
  RecoveredRecord_004E48F0_57009E81 *local_8;

  if (g_packedRecords_A62x8[param_1->field_0024].field1972_0x9e6 == nullptr) {
    local_8 = param_1;
    pDVar1 = st::fn_006AE290(nullptr,10,4,10);
    g_packedRecords_A62x8[param_1->field_0024].field1972_0x9e6 = pDVar1;
  }
  local_8 = param_1;

  st::fn_006AE1C0
            (g_packedRecords_A62x8[param_1->field_0024].field1972_0x9e6,&local_8);
  return 0;
}

// 004E4990 FUN_004e4990
#line 4 "decomp/ST.exe/functions/004E4990/decomp.c"
/* [STPrototypeApplier] Propagated parameter 0.
   Evidence: 004B9A40 -> 004E4990 @ 004B9B30; TLOBaseTy::sub_004B9A40 this; stable alias ESI */

undefined4 __fastcall st::fn_004E4990(TLOBaseTy *param_1)

{
  DArrayTy *array;
  uint index;
  TLOBaseTy *local_8;

  array = g_packedRecords_A62x8[(int)param_1->field_0024].field1972_0x9e6;
  if (array != nullptr) {
    index = 0;
    local_8 = param_1;
    if (0 < (int)array->count) {
      do {

        st::fn_006ACC70(array,index,&local_8);
        if (local_8 == param_1) {

          st::fn_006B0C70(g_packedRecords_A62x8[(int)param_1->field_0024].field1972_0x9e6,index);
          break;
        }
        index = index + 1;
        array = g_packedRecords_A62x8[(int)param_1->field_0024].field1972_0x9e6;
      } while ((int)index < (int)array->count);
    }
    if ((g_packedRecords_A62x8[(int)param_1->field_0024].field1972_0x9e6)->count == 0) {
      st::fn_006AE110(g_packedRecords_A62x8[(int)param_1->field_0024].field1972_0x9e6);
      g_packedRecords_A62x8[(int)param_1->field_0024].field1972_0x9e6 = nullptr;
    }
  }
  return 0;
}

// 004E4AA0 FUN_004e4aa0
#line 4 "decomp/ST.exe/functions/004E4AA0/decomp.c"
undefined4 __fastcall st::fn_004E4AA0(int *param_1)

{
  uint uVar1;

  param_1[0x134] = -1;
  param_1[0x135] = 0;
  uVar1 = g_playSystem_00802A38->field_00E4;
  param_1[0x137] = 0;
  param_1[0x139] = 0;
  param_1[0x138] = 0;
  param_1[0x136] = uVar1;
  if ((param_1[0x16b] == 0x3d) || (param_1[0x16b] == 0x5d)) {

    st::fn_00401B18(reinterpret_cast<STMineSetC *>(param_1));
  }
  return 0;
}

// 004E4B10 FUN_004e4b10
#line 4 "decomp/ST.exe/functions/004E4B10/decomp.c"
undefined4 __fastcall st::fn_004E4B10(RecoveredRecordView_004E4B10_46382483 *param_1)

{
  if ((param_1->field_0245 == 0) && (param_1->field_04D4 < 0x28)) {
    if (param_1->field_04D8 + 0x1c <= g_playSystem_00802A38->field_00E4) {
      param_1->field_04D8 = g_playSystem_00802A38->field_00E4;
      param_1->field_04D4 = param_1->field_04D4 + 1;
    }
  }
  return 0;
}

// 004E4B60 FUN_004e4b60
#line 4 "decomp/ST.exe/functions/004E4B60/decomp.c"
/* [STSwitchEnumApplier] Switch target field_0245 uses
   /SubmarineTitans/Recovered/Enums/STMineSetC_field_0245State. Cases:
   CASE_0=0;CASE_1=1;CASE_2=2;CASE_6=6 */

undefined4 __fastcall st::fn_004E4B60(STMineSetC *param_1)

{
  byte bVar1;
  byte bVar2;
  int iVar3;

  switch(param_1->field_0245) {
  case CASE_0:
    if ((param_1->field_05AC == 0x36) || (param_1->field_05AC == 0x5d)) {
      if (param_1->field_0024 != param_1->field_023D) {
        /* ST_CALLSITE[004E4BA2]: CALL 0x004049b7; direct=004049B7 LookupRecordByte */
        bVar1 = st::fn_004049B7((char)param_1->field_023D);
        iVar3 = param_1->field_0235;
        /* ST_CALLSITE[004E4BC7]: CALL 0x004049b7; direct=004049B7 LookupRecordByte */
        bVar2 = st::fn_004049B7((char)param_1->field_0024);
        if ((&DAT_007e1984)[(uint)bVar2 + (iVar3 * 3 + (uint)bVar1) * 3] == '\0') {
          return 0;
        }
      }
      if (param_1->field_04DC == 0) {

        iVar3 = st::fn_0040186B(param_1->field_0024,
                                   *(int *)(&DAT_00798fb0 + param_1->field_0239 * 4));
        iVar3 = *(int *)(&DAT_00798f98 + (iVar3 + param_1->field_0239 * 2) * 4);
        param_1->field_04D0 = iVar3;
        st::fn_00405835(param_1,iVar3);
        param_1->field_04DC = 1;
        return 0;
      }
    }
    break;
  case CASE_1:
  case CASE_2:
  case CASE_6:
    if ((((param_1->field_05AC == 0x36) || (param_1->field_05AC == 0x5d)) &&
        (0 < param_1->field_04D0)) && (param_1->field_04DC != 0)) {
      st::fn_00401776(reinterpret_cast<RecoveredRecordView_0041CF50_A204ECAD *>(param_1));
      param_1->field_04DC = 0;
    }
    if ((param_1->field_05AC == 0x3d) || (param_1->field_05AC == 0x5d)) {
      if (param_1->field_04E0 != 0) {
        st::fn_00401F3C(reinterpret_cast<RecoveredRecordView_0041D100_F8DD70B8 *>(param_1));
        param_1->field_04E0 = 0;
      }
      if (param_1->field_04E4 != 0) {
        /* ST_CALLSITE[004E4CB5]: CALL 0x0040216c; direct=0040216C STMineSetC::sub_0041D2B0 */
        st::fn_0040216C(param_1);
        param_1->field_04E4 = 0;
      }
    }
  }
  return 0;
}

// 004E4D60 FUN_004e4d60
#line 4 "decomp/ST.exe/functions/004E4D60/decomp.c"
/* [STPrototypeApplier] Propagated parameter 0.
   Evidence: 004E51B0 -> 004E4D60 @ 004E5702 */

undefined4 __fastcall st::fn_004E4D60(RecoveredRecordView_004E4D60_1AFEFB7D *param_1)

{
  byte bVar1;
  byte bVar2;
  int iVar3;

  if ((param_1->field_0245 == 0) && ((param_1->field_05AC == 0x36 || (param_1->field_05AC == 0x5d)))
     ) {
    if (param_1->field_04DC != 0) {
      st::fn_00401776(reinterpret_cast<RecoveredRecordView_0041CF50_A204ECAD *>(param_1));
      param_1->field_04DC = 0;
    }
    if (*(int *)&param_1->field_0x24 != param_1->field_023D) {
      /* ST_CALLSITE[004E4DBE]: CALL 0x004049b7; direct=004049B7 LookupRecordByte */
      bVar1 = st::fn_004049B7((char)param_1->field_023D);
      iVar3 = param_1->field_0235;
      /* ST_CALLSITE[004E4DE5]: CALL 0x004049b7; direct=004049B7 LookupRecordByte */
      bVar2 = st::fn_004049B7(param_1->field_0x24);
      if ((&DAT_007e1984)[(uint)bVar2 + ((uint)bVar1 + iVar3 * 3) * 3] == '\0') {
        return 0;
      }
    }

    iVar3 = st::fn_0040186B(*(int *)&param_1->field_0x24,
                               *(int *)(&DAT_00798fb0 + param_1->field_0239 * 4));
    iVar3 = *(int *)(&DAT_00798f98 + (iVar3 + param_1->field_0239 * 2) * 4);
    param_1->field_04D0 = iVar3;
    st::fn_00405835(param_1,iVar3);
    param_1->field_04DC = 1;
  }
  return 0;
}

// 004E4E90 FUN_004e4e90
#line 4 "decomp/ST.exe/functions/004E4E90/decomp.c"
undefined4 __thiscall st::fn_004E4E90(void *this,int param_1,int param_2)

{
  int iVar1;

  if ((g_visibleClass_00802A88 != nullptr) && (0x27 < STField<int>(this,0x4d4))) {
    /* ST_CALLSITE[004E4EBB]: CALL 0x004040a7; direct=004040A7 VisibleClassTy::sub_0055AD00 */
    iVar1 = st::fn_004040A7
                      (g_visibleClass_00802A88,param_1,param_2,2,STField<uint>(this,0x24),7);
    if (iVar1 == 0) {
      /* ST_CALLSITE[004E4ED9]: CALL 0x00401fd2; direct=00401FD2 VisibleClassTy::VisHoleCreate */
      st::fn_00401FD2
                (g_visibleClass_00802A88,param_1,param_2,(undefined *)0x2,
                 STField<uint>(this,0x24),(undefined *)0x7,500);
      STField<undefined4>(this,0x4d4) = 0;
      STField<uint>(this,0x4d8) = g_playSystem_00802A38->field_00E4;
    }
  }
  return 0;
}

// 004E4F30 FUN_004e4f30
#line 4 "decomp/ST.exe/functions/004E4F30/decomp.c"
/* [STPrototypeApplier] Propagated parameter 0.
   Evidence: 004E51B0 -> 004E4F30 @ 004E5728 */

undefined4 __fastcall st::fn_004E4F30(STMineSetC *param_1)

{
  int iVar1;
  byte bVar2;
  int local_EAX_85;
  int local_EAX_124;
  int iVar3;
  int uVar2;
  int uVar3;

  if ((param_1->field_05AC != 0x5d) && (param_1->field_05AC != 0x3d)) {
    return 0;
  }
  if (param_1->field_04E0 != 0) {
    st::fn_00401F3C(reinterpret_cast<RecoveredRecordView_0041D100_F8DD70B8 *>(param_1));
    param_1->field_04E0 = 0;
  }
  if (param_1->field_0024 != param_1->field_023D) {
    /* ST_CALLSITE[004E4F85]: CALL 0x004049b7; direct=004049B7 LookupRecordByte */
    local_EAX_85 = st::fn_004049B7((char)param_1->field_023D);
    iVar3 = param_1->field_0235;
    /* ST_CALLSITE[004E4FAC]: CALL 0x004049b7; direct=004049B7 LookupRecordByte */
    local_EAX_124 = st::fn_004049B7((char)param_1->field_0024);
    local_EAX_124 = (int)(byte)local_EAX_124;
    if ((&DAT_007e1984)[local_EAX_124 + ((uint)(byte)local_EAX_85 + iVar3 * 3) * 3] == '\0')
    goto LAB_004e4ffe;
  }
  if ((param_1->field_05AC != 0x5d) ||

     (iVar3 = st::fn_0040186B(param_1->field_0024,0x46), iVar3 != 0)) {
    st::fn_0040281A(param_1,*(int *)(&DAT_00798fbc + param_1->field_0239 * 4));
    param_1->field_04E0 = 1;
  }
LAB_004e4ffe:
  if (param_1->field_05AC == 0x5d) {
    iVar3 = 0x4a;
  }
  else if ((param_1->field_05AC == 0x3d) &&
          /* ST_CALLSITE[004E501F]: CALL 0x004049b7; direct=004049B7 LookupRecordByte */
          (bVar2 = st::fn_004049B7((char)param_1->field_0024), bVar2 == 1)) {
    iVar3 = 0x12;
  }
  else {
    iVar3 = 0;
  }
  if (param_1->field_04E4 != 0) {
    /* ST_CALLSITE[004E503F]: CALL 0x0040216c; direct=0040216C STMineSetC::sub_0041D2B0 */
    st::fn_0040216C(param_1);
    param_1->field_04E4 = 0;
  }
  if (param_1->field_0024 != param_1->field_023D) {
    /* ST_CALLSITE[004E5063]: CALL 0x004049b7; direct=004049B7 LookupRecordByte */
    uVar2 = st::fn_004049B7((char)param_1->field_023D);
    iVar1 = param_1->field_0235;
    /* ST_CALLSITE[004E508A]: CALL 0x004049b7; direct=004049B7 LookupRecordByte */
    uVar3 = st::fn_004049B7((char)param_1->field_0024);
    uVar3 = (int)(byte)uVar3;
    if ((&DAT_007e1984)[uVar3 + ((uint)(byte)uVar2 + iVar1 * 3) * 3] == '\0') {
      return 0;
    }
  }

  if ((iVar3 != 0) && (iVar3 = st::fn_0040186B(param_1->field_0024,iVar3), iVar3 == 0)) {
    return 0;
  }
  /* ST_CALLSITE[004E50BC]: CALL 0x00402b3f; direct=00402B3F STMineSetC::sub_0041D1A0 */
  st::fn_00402B3F(param_1,10);
  param_1->field_04E4 = 1;
  return 0;
}

// 004E5140 FUN_004e5140
#line 4 "decomp/ST.exe/functions/004E5140/decomp.c"
void __cdecl st::fn_004E5140(int param_1)

{
  if ((-1 < param_1) && (param_1 < 8)) {
    g_packedRecords_A62x8[param_1].field393_0x313 = 0;
    *(undefined4 *)&g_packedRecords_A62x8[param_1].field_0x317 = 0;
    *(undefined4 *)&g_packedRecords_A62x8[param_1].field_0x31b = 0;
    *(undefined4 *)&g_packedRecords_A62x8[param_1].field_0x31f = 0;
    *(undefined4 *)&g_packedRecords_A62x8[param_1].field_0x323 = 0;
    g_packedRecords_A62x8[param_1].field1600_0x7d6 = 0;
  }
  return;
}

// 004E51B0 FUN_004e51b0
#line 4 "decomp/ST.exe/functions/004E51B0/decomp.c"
undefined4 __stdcall st::fn_004E51B0(int *param_1,uint *param_2,uint *param_3)

{
  int *piVar1;
  char cVar2;
  uint uVar3;
  byte *pbVar4;
  int *piVar5;
  int *piVar6;
  int iVar9;
  int local_EAX_1316;
  int iVar7;
  int iVar8;
  uint *puVar9;
  int iVar10;
  byte *puVar12;
  int *piVar13;
  byte *puVar14;
  byte *puVar15;
  uint local_30;
  uint local_2c;
  uint local_28;
  uint local_24;
  int local_20;
  undefined **local_1c;
  int local_18;
  uint *local_14;
  int local_10;
  int local_c;
  uint local_8;
  uint *puVar11;

  piVar5 = param_1;
  if (((int)param_1 < 0) || (7 < (int)param_1)) {
    return 0;
  }
  if ((int)param_3 < (int)param_2) {
    /* ST_PSEUDO[stack_slot_reuse]: compiler reused a dead incoming argument slot; split the post-write lifetime into a local variable */
    param_3 = param_2;
  }
  /* ST_PSEUDO[flattened_global_record_array]: expected typedRecordArray[index].field after inferred base/stride proof */
  iVar10 = (int)param_1 * 0xa62;
  local_c = (byte)g_packedRecords_A62x8[(int)param_1].field0_0x0 - 1;
  *(undefined4 *)&g_packedRecords_A62x8[(int)param_1].field_0x2eb = 0;
  *(undefined4 *)&g_packedRecords_A62x8[(int)param_1].field_0x2ef = 0;
  *(undefined4 *)&g_packedRecords_A62x8[(int)param_1].field_0x2f3 = 0;
  *(undefined4 *)&g_packedRecords_A62x8[(int)param_1].field_0x2f7 = 0;
  *(undefined4 *)&g_packedRecords_A62x8[(int)param_1].field_0x2fb = 0;
  g_packedRecords_A62x8[(int)param_1].field376_0x2ff = 0;
  *(undefined4 *)&g_packedRecords_A62x8[(int)param_1].field_0x303 = 0;
  *(undefined4 *)&g_packedRecords_A62x8[(int)param_1].field_0x307 = 0;
  *(undefined4 *)&g_packedRecords_A62x8[(int)param_1].field_0x30b = 0;
  *(undefined4 *)&g_packedRecords_A62x8[(int)param_1].field_0x30f = 0;
  memset(&g_packedRecords_A62x8[(int)param_1].field410_0x327, 0, 0x26c); /* compiler bulk-zero initialization */
  iVar7 = 0;
  puVar12 = reinterpret_cast<byte *>((&DAT_00798fd8));
  puVar15 = reinterpret_cast<byte *>(&g_packedRecords_A62x8[(int)param_1].field1445_0x73b);
  memmove(puVar15, puVar12, 0x9b); /* compiler REP MOVS byte copy */
  local_30 = g_bitset_00800F30[local_c * 4] | g_bitset_00800FB0[local_c * 4];
  local_2c = g_bitset_00800F30[local_c * 4 + 1] | g_bitset_00800FB0[local_c * 4 + 1];
  local_28 = g_bitset_00800F30[local_c * 4 + 2] | g_bitset_00800FB0[local_c * 4 + 2];
  local_24 = g_bitset_00800F30[local_c * 4 + 3] | g_bitset_00800FB0[local_c * 4 + 3];
  local_8 = 1;
  local_1c = (undefined **)&PTR_DAT_007bfc04 + local_c;
  do {
    if ((*local_1c)[local_8] != '\0') {
      local_18 = iVar10 + 0x7f510b;
      pbVar4 = (byte *)(local_18 + (st::storage_bit_cast<int>(static_cast<uint32_t>(local_8 ^ 7)) >> 3));
      *pbVar4 = *pbVar4 | '\x01' << ((local_8 ^ 7) & 7);
    }
    local_8 = local_8 + 1;
  } while ((int)local_8 < 0x9b);
  if (0 < (int)param_2) {
    local_14 = param_2;
    /* ST_PSEUDO[stack_slot_reuse]: compiler reused a dead incoming argument slot; split the post-write lifetime into a local variable */
    param_2 = reinterpret_cast<uint *>((&DAT_00799074 + local_c * 0x1c2));
    do {
      iVar7 = 0;
      puVar11 = param_2;
      do {
        uVar3 = *puVar11;
        if (uVar3 == 0) break;
        if (*(int *)(iVar10 + 0x7f5147 + uVar3 * 4) < (int)(uint)(byte)puVar11[1]) {
          *(uint *)(iVar10 + 0x7f5147 + uVar3 * 4) = (uint)(byte)puVar11[1];
        }
        iVar7 = iVar7 + 1;
        puVar11 = (uint *)((int)puVar11 + 5);
      } while (iVar7 < 0x1e);
      param_2 = (uint *)((int)param_2 + 0x96);
      local_14 = (uint *)((int)local_14 + -1);
    } while (local_14 != nullptr);
  }
  iVar7 = (int)param_3 + 1;
  if (iVar7 < 3) {
    local_14 = reinterpret_cast<uint *>((&DAT_00799074 + (iVar7 + local_c * 3) * 0x96));
    local_18 = 3 - iVar7;
    do {
      local_8 = 0;
      puVar9 = local_14;
      do {
        uVar3 = *puVar9;
        if (uVar3 == 0) break;
        if (*(char *)((int)&DAT_00798fd8 + uVar3) == '\x01') {
          pbVar4 = (byte *)(iVar10 + 0x7f510b + (st::storage_bit_cast<int>(static_cast<uint32_t>(uVar3 ^ 7)) >> 3));
          *pbVar4 = *pbVar4 & ~('\x01' << ((uVar3 ^ 7) & 7));
          local_20 = iVar10 + 0x7f511f;
          pbVar4 = (byte *)(local_20 + (st::storage_bit_cast<int>(static_cast<uint32_t>(uVar3 ^ 7)) >> 3));
          *pbVar4 = *pbVar4 & ~('\x01' << ((uVar3 ^ 7) & 7));
        }
        else {
          iVar7 = (byte)puVar9[1] - 1;
          if ((-1 < iVar7) && (iVar7 < (int)(uint)*(byte *)(iVar10 + 0x7f555b + uVar3))) {
            *(byte *)(iVar10 + 0x7f555b + uVar3) = (byte)puVar9[1] - 1;
          }
        }
        local_8 = local_8 + 1;
        puVar9 = (uint *)((int)puVar9 + 5);
      } while ((int)local_8 < 0x1e);
      local_14 = (uint *)((int)local_14 + 0x96);
      local_18 = local_18 + -1;
    } while (local_18 != 0);
  }
  param_3 = (uint *)0x1;
LAB_004e5403:
  if (((*local_1c)[(int)param_3] != '\0') &&
     ((*(byte *)(iVar10 + 0x7f510b + (st::storage_bit_cast<int>(static_cast<uint32_t>((uint)param_3 ^ 7)) >> 3)) >> (((uint)param_3 ^ 7) & 7) &
      1) != 0)) {
    iVar7 = *(int *)(iVar10 + 0x7f5147 + (int)param_3 * 4);
    if (iVar7 < (int)(uint)*(byte *)(iVar10 + 0x7f555b + (int)param_3)) {
      iVar8 = 0;
      piVar6 = reinterpret_cast<int *>((&PTR_DAT_007c0dc8)[local_c]);
      puVar9 = (uint *)*piVar6;
      piVar13 = piVar6;
      while (puVar9 != nullptr) {
        if ((puVar9 == param_3) && (st::storage_bit_cast<uint>(static_cast<uint32_t>(((byte *)piVar13)[1])) == iVar7 + 1U)) {
          iVar7 = 0;
          if (*(int *)(iVar8 * 0x19 + 5 + (int)piVar6) == 0) goto LAB_004e54d9;
          piVar6 = (int *)(iVar8 * 0x19 + 5 + (int)piVar6);
          goto LAB_004e54b9;
        }
        piVar1 = (int *)((int)piVar13 + 0x19);
        piVar13 = (int *)((int)piVar13 + 0x19);
        iVar8 = iVar8 + 1;
        puVar9 = (uint *)*piVar1;
      }
    }
    else {
      pbVar4 = (byte *)(iVar10 + 0x7f511f + (st::storage_bit_cast<int>(static_cast<uint32_t>((uint)param_3 ^ 7)) >> 3));
      *pbVar4 = *pbVar4 & ~('\x01' << (((uint)param_3 ^ 7) & 7));
    }
  }
  goto cf_continue_loop_004E5505;
  while( true ) {
    if (*(int *)(iVar10 + 0x7f5147 + *piVar6 * 4) < (int)(uint)((byte *)piVar6)[1]) {
      pbVar4 = (byte *)(iVar10 + 0x7f511f + (st::storage_bit_cast<int>(static_cast<uint32_t>((uint)param_3 ^ 7)) >> 3));
      *pbVar4 = *pbVar4 & ~('\x01' << (((uint)param_3 ^ 7) & 7));
      goto cf_continue_loop_004E5505;
    }
    piVar13 = (int *)((int)piVar6 + 5);
    piVar6 = (int *)((int)piVar6 + 5);
    iVar7 = iVar7 + 1;
    if (*piVar13 == 0) break;
LAB_004e54b9:
    if (3 < iVar7) break;
  }
LAB_004e54d9:
  pbVar4 = (byte *)(iVar10 + 0x7f511f + (st::storage_bit_cast<int>(static_cast<uint32_t>((uint)param_3 ^ 7)) >> 3));
  *pbVar4 = *pbVar4 | '\x01' << (((uint)param_3 ^ 7) & 7);
cf_continue_loop_004E5505:
  param_3 = (uint *)((int)param_3 + 1);
  if (0x9a < (int)param_3) {
    param_3 = reinterpret_cast<uint *>(&g_packedRecords_A62x8[(int)param_1].field_0x69b);
    param_2 = (uint *)0x1;
    puVar14 = &DAT_007c0dd4;
    local_10 = iVar10;
    do {

      iVar7 = st::fn_006B0FD0((int)&local_30);
      if (iVar7 != 0) {
        iVar7 = 1;
        *param_3 = 1;
        cVar2 = puVar14[1];
        while( true ) {
          if ((cVar2 == '\0') || (2 < iVar7)) goto LAB_004e5598;
          local_20 = iVar10 + 0x7f510b;
          local_1c = (undefined **)(uint)(byte)puVar14[iVar7];
          if ((*(byte *)(local_20 + (st::storage_bit_cast<int>(static_cast<uint32_t>((uint)local_1c ^ 7)) >> 3)) >> (((uint)local_1c ^ 7) & 7)
              & 1) == 0) break;
          cVar2 = puVar14[iVar7 + 1];
          iVar7 = iVar7 + 1;
        }
        *param_3 = 0;
      }
LAB_004e5598:
      puVar14 = puVar14 + 3;
      param_2 = (uint *)((int)param_2 + 1);
      param_3 = param_3 + 1;
    } while ((int)puVar14 < 0x7c0e4c);
    param_2 = &g_packedRecords_A62x8[(int)piVar5].field1024_0x593;
    param_3 = (uint *)0x32;
    do {

      iVar10 = st::fn_006B0FD0((int)&local_30);
      iVar7 = local_10;
      if (iVar10 != 0) {
        *param_2 = 1;
        iVar10 = 1;
        cVar2 = (&DAT_007c0e4d)[(local_c * 0x42 + -0x32 + (int)param_3) * 3];
        while( true ) {
          if ((cVar2 == '\0') || (2 < iVar10)) goto LAB_004e5655;
          iVar8 = (local_c * 0x42 + -0x32 + (int)param_3) * 3;
          local_1c = (undefined **)(uint)(byte)(&DAT_007c0e4c)[iVar10 + iVar8];
          local_20 = local_10 + 0x7f510b;
          if ((*(byte *)(local_20 + (st::storage_bit_cast<int>(static_cast<uint32_t>((uint)local_1c ^ 7)) >> 3)) >> (((uint)local_1c ^ 7) & 7)
              & 1) == 0) break;
          cVar2 = (&DAT_007c0e4d)[iVar10 + iVar8];
          iVar10 = iVar10 + 1;
        }
        *param_2 = 0;
      }
LAB_004e5655:
      param_3 = (uint *)((int)param_3 + 1);
      param_2 = param_2 + 1;
      if (0x73 < (int)param_3) {
        iVar10 = *(int *)((int)&g_packedRecords_A62x8[0].field1966_0x9ce + local_10);
        if (iVar10 != 0) {
          STField<undefined4>(iVar10,0x4) = 0;

          iVar9 = st::fn_006B1190(*(DArrayTy **)
                                 ((int)&g_packedRecords_A62x8[0].field1966_0x9ce + local_10),
                                reinterpret_cast<byte *>(&param_1));
          while (-1 < iVar9) {

            st::fn_004031AC(reinterpret_cast<RecoveredRecordView_004DDCC0_A8DE46ED *>(param_1));

            iVar9 = st::fn_006B1190(*(DArrayTy **)
                                   ((int)&g_packedRecords_A62x8[0].field1966_0x9ce + iVar7),
                                  reinterpret_cast<byte *>(&param_1));
          }
        }
        iVar10 = *(int *)((int)&g_packedRecords_A62x8[0].field3_0x9 + iVar7);
        if (iVar10 != 0) {
          STField<undefined4>(iVar10,0x4) = 0;

          local_EAX_1316 =
               st::fn_006B1190(*(DArrayTy **)((int)&g_packedRecords_A62x8[0].field3_0x9 + iVar7),
                             reinterpret_cast<byte *>(&param_1));
          while (-1 < local_EAX_1316) {
            if (param_1 != nullptr) {
              /* ST_CALLSITE[004E56EA]: CALL dword ptr [EDX + 0x2c]; [STIndirectCallsiteApplier] exact slot 0x2C; mode=structural-presentation; signature=__thiscall;/undefined4;pointer:/void */
              iVar10 = STStructuralVirtualCall<undefined4>(param_1, 0x2C);
              /* ST_CALLSITE[004E56F7]: CALL dword ptr [EAX + 0x2c]; [STIndirectCallsiteApplier] exact slot 0x2C; mode=structural-presentation; signature=__thiscall;/undefined4;pointer:/void */
              if ((iVar10 == 0x36) || (iVar10 = STStructuralVirtualCall<undefined4>(param_1, 0x2C), iVar10 == 0x5d)) {

                st::fn_00402D6F(reinterpret_cast<RecoveredRecordView_004E4D60_1AFEFB7D *>(param_1));
              }
              if (param_1 != nullptr) {
                /* ST_CALLSITE[004E5710]: CALL dword ptr [EDX + 0x2c]; [STIndirectCallsiteApplier] exact slot 0x2C; mode=structural-presentation; signature=__thiscall;/undefined4;pointer:/void */
                iVar10 = STStructuralVirtualCall<undefined4>(param_1, 0x2C);
                /* ST_CALLSITE[004E571D]: CALL dword ptr [EAX + 0x2c]; [STIndirectCallsiteApplier] exact slot 0x2C; mode=structural-presentation; signature=__thiscall;/undefined4;pointer:/void */
                if ((iVar10 == 0x5d) || (iVar10 = STStructuralVirtualCall<undefined4>(param_1, 0x2C), iVar10 == 0x3d))
                {

                  st::fn_00401B18(reinterpret_cast<STMineSetC *>(param_1));
                }
                if ((param_1 != nullptr) &&
                   /* ST_CALLSITE[004E5736]: CALL dword ptr [EDX + 0x2c]; [STIndirectCallsiteApplier] exact slot 0x2C; mode=structural-presentation; signature=__thiscall;/undefined4;pointer:/void */
                   (((iVar10 = STStructuralVirtualCall<undefined4>(param_1, 0x2C), iVar10 == 5 ||
                     /* ST_CALLSITE[004E5743]: CALL dword ptr [EAX + 0x2c]; [STIndirectCallsiteApplier] exact slot 0x2C; mode=structural-presentation; signature=__thiscall;/undefined4;pointer:/void */
                     (iVar10 = STStructuralVirtualCall<undefined4>(param_1, 0x2C), iVar10 == 0x21)) ||
                    /* ST_CALLSITE[004E5750]: CALL dword ptr [EDX + 0x2c]; [STIndirectCallsiteApplier] exact slot 0x2C; mode=structural-presentation; signature=__thiscall;/undefined4;pointer:/void */
                    (iVar10 = STStructuralVirtualCall<undefined4>(param_1, 0x2C), iVar10 == 0x11)))) {
                  st::fn_004025EA(reinterpret_cast<RecoveredRecordView_00494AE0_424326F5 *>(param_1));
                }
              }
            }

            local_EAX_1316 =
                 st::fn_006B1190(*(DArrayTy **)((int)&g_packedRecords_A62x8[0].field3_0x9 + iVar7),
                               reinterpret_cast<byte *>(&param_1));
          }
        }
        return 0;
      }
    } while( true );
  }
  goto LAB_004e5403;
}

// 004E5910 FUN_004e5910
#line 4 "decomp/ST.exe/functions/004E5910/decomp.c"
/* [STAbiConsistencyApplier] full_eax_return: return=/int Evidence: all observed callers consume
   full EAX (12), none consume AL/AX, and every RET path defines full EAX; sites=004C7860 @ 004C78CF
   -> TEST TEST EAX,EAX | 004E3200 @ 004E32B2 -> TEST TEST EAX,EAX | 004E5990 @ 004E59BF -> MOV MOV
   ESI,EAX | 004E6280 @ 004E62AE -> TEST TEST EAX,EAX | 004E6FE0 @ 004E7057 -> TEST TEST EAX,EAX |
   004E70F0 @ 004E7190 -> TEST TEST EAX,EAX | 004E7230 @ 004E72E5 -> TEST TEST EAX,EAX | 004E75F0 @
   004E7663 -> TEST TEST EAX,EAX | 00516480 @ 00516726 -> TEST TEST EAX,EAX | 00516480 @ 005167BC ->
   TEST TEST EAX,EAX | 00516A40 @ 00516C3A -> TEST TEST EAX,EAX | 0067B520 @ 0067B64C -> TEST TEST
   EAX,EAX */

int __stdcall st::fn_004E5910(int param_1,uint param_2)

{
  if ((((-1 < param_1) && (param_1 < 8)) && (0 < (int)param_2)) && ((int)param_2 < 0x9b)) {
    return (uint)((*(byte *)(STRecordByteAddress(g_packedRecords_A62x8, param_1, 0x2EB) + (st::storage_bit_cast<int>(static_cast<uint32_t>(param_2 ^ 7)) >> 3)) >>
                   ((param_2 ^ 7) & 7) & 1) != 0);
  }
  return 0;
}

// 004E5990 FUN_004e5990
#line 1 "decomp/ST.exe/functions/004E5990/decomp.c"

int __stdcall st::fn_004E5990(int param_1,uint param_2,int param_3)

{
  int iVar1;
  int iVar2;

  if ((((-1 < param_1) && (param_1 < 8)) && (0 < (int)param_2)) &&
     (((int)param_2 < 0x9b && (-1 < param_3)))) {

    iVar1 = st::fn_0040524F(param_1,param_2);
    if (iVar1 != 0) {

      iVar2 = st::fn_0040530D(param_1,param_2);
      if (iVar2 < param_3) {
        iVar1 = 0;
      }
    }
    return iVar1;
  }
  return 0;
}

// 004E5A10 FUN_004e5a10
#line 4 "decomp/ST.exe/functions/004E5A10/decomp.c"
void __stdcall st::fn_004E5A10(int param_1,uint param_2)

{
  byte *pbVar1;

  if ((((-1 < param_1) && (param_1 < 8)) && (0 < (int)param_2)) && ((int)param_2 < 0x9b)) {
    pbVar1 = (byte *)(STRecordByteAddress(g_packedRecords_A62x8, param_1, 0x2EB) + (st::storage_bit_cast<int>(static_cast<uint32_t>(param_2 ^ 7)) >> 3));
    *pbVar1 = *pbVar1 | '\x01' << ((param_2 ^ 7) & 7);
  }
  return;
}

// 004E5A80 FUN_004e5a80
#line 4 "decomp/ST.exe/functions/004E5A80/decomp.c"
void __stdcall st::fn_004E5A80(int param_1,uint param_2)

{
  byte *pbVar1;

  if ((((-1 < param_1) && (param_1 < 8)) && (0 < (int)param_2)) && ((int)param_2 < 0x9b)) {
    pbVar1 = (byte *)(STRecordByteAddress(g_packedRecords_A62x8, param_1, 0x2EB) + (st::storage_bit_cast<int>(static_cast<uint32_t>(param_2 ^ 7)) >> 3));
    *pbVar1 = *pbVar1 & ~('\x01' << ((param_2 ^ 7) & 7));
  }
  return;
}

// 004E5AF0 FUN_004e5af0
#line 4 "decomp/ST.exe/functions/004E5AF0/decomp.c"
void __stdcall st::fn_004E5AF0(int param_1,uint param_2,int param_3)

{
  int iVar1;

  if ((((-1 < param_1) && (param_1 < 8)) && (0 < (int)param_2)) && ((int)param_2 < 0x9b)) {

    iVar1 = st::fn_00401E1F(param_1,param_2);
    if (iVar1 == 0) {
      st::fn_004011BD(param_1,param_2);

      iVar1 = st::fn_0040530D(param_1,param_2);
      if (iVar1 < param_3) {
        *(char *)(param_2 + STRecordByteAddress(g_packedRecords_A62x8, param_1, 0x73B)) = (char)param_3;
      }
    }
  }
  return;
}

// 004E5B80 FUN_004e5b80
#line 4 "decomp/ST.exe/functions/004E5B80/decomp.c"
void __stdcall st::fn_004E5B80(int param_1,uint param_2,int param_3)

{
  int iVar1;

  if ((((-1 < param_1) && (param_1 < 8)) && (0 < (int)param_2)) && ((int)param_2 < 0x9b)) {

    iVar1 = st::fn_00401E1F(param_1,param_2);
    if (iVar1 == 0) {
      if ((*(char *)((int)&DAT_00798fd8 + param_2) == '\x01') || (param_3 < 2)) {
        st::fn_004053F8(param_1,param_2);
        st::fn_00403BB6(param_1,param_2);
      }
      else if (param_3 + -1 < (int)(uint)*(byte *)(param_2 + STRecordByteAddress(g_packedRecords_A62x8, param_1, 0x73B))) {
        *(char *)(param_2 + STRecordByteAddress(g_packedRecords_A62x8, param_1, 0x73B)) = (char)param_3 + -1;
        return;
      }
    }
  }
  return;
}

// 004E5C40 FUN_004e5c40
#line 4 "decomp/ST.exe/functions/004E5C40/decomp.c"
/* [STPrototypeApplier] Propagated parameter 0.
   Evidence: 004C7860 -> 004E5C40 @ 004C7A3B; /TLOBaseTy+0x24 | 004E68A0 -> 004E5C40 @ 004E69AF;
   FUN_004e68a0 parameter param_1 | 004E6B40 -> 004E5C40 @ 004E6BC4; FUN_004e6b40 parameter param_1
   | 004E6D00 -> 004E5C40 @ 004E6DAA; FUN_004e6d00 parameter param_1 */

bool __stdcall st::fn_004E5C40(byte *param_1,uint param_2)

{
  if ((((-1 < (int)param_1) && ((int)param_1 < 8)) && (0 < (int)param_2)) && ((int)param_2 < 0x9b))
  {
    return (*(byte *)(STRecordByteAddress(g_packedRecords_A62x8, (int)param_1, 0x2FF) + (st::storage_bit_cast<int>(static_cast<uint32_t>(param_2 ^ 7)) >> 3)) >>
            ((param_2 ^ 7) & 7) & 1) != 0;
  }
  return false;
}

// 004E5D50 FUN_004e5d50
#line 4 "decomp/ST.exe/functions/004E5D50/decomp.c"
/* [STReturnSemanticsApplier] ignored_eax_void.
   Evidence: all observed direct callers ignore the return register (ignored=2, used=0), and
   decompilation contains no value return */

void __stdcall st::fn_004E5D50(int param_1,uint param_2)

{
  byte *pbVar1;

  if ((((-1 < param_1) && (param_1 < 8)) && (0 < (int)param_2)) && ((int)param_2 < 0x9b)) {
    pbVar1 = (byte *)(STRecordByteAddress(g_packedRecords_A62x8, param_1, 0x2FF) + (st::storage_bit_cast<int>(static_cast<uint32_t>(param_2 ^ 7)) >> 3));
    *pbVar1 = *pbVar1 | '\x01' << ((param_2 ^ 7) & 7);
  }
  return;
}

// 004E5DC0 FUN_004e5dc0
#line 4 "decomp/ST.exe/functions/004E5DC0/decomp.c"
void __stdcall st::fn_004E5DC0(int param_1,uint param_2)

{
  byte *pbVar1;

  if ((((-1 < param_1) && (param_1 < 8)) && (0 < (int)param_2)) && ((int)param_2 < 0x9b)) {
    pbVar1 = (byte *)(STRecordByteAddress(g_packedRecords_A62x8, param_1, 0x2FF) + (st::storage_bit_cast<int>(static_cast<uint32_t>(param_2 ^ 7)) >> 3));
    *pbVar1 = *pbVar1 & ~('\x01' << ((param_2 ^ 7) & 7));
  }
  return;
}

// 004E5E30 FUN_004e5e30
#line 4 "decomp/ST.exe/functions/004E5E30/decomp.c"
int __stdcall st::fn_004E5E30(int param_1,uint *param_2)

{
  bool bVar1;
  /* ST_PSEUDO[return_width_artifact]: candidate call-output artifact: verify return width, clobbers, or x87 state */
  undefined3 extraout_var;
  int iVar2;
  uint uVar3;

  iVar2 = 0;
  if ((-1 < param_1) && (param_1 < 8)) {
    uVar3 = 0;
    do {
      bVar1 = st::fn_00403396((byte *)param_1,uVar3);
      /* ST_PSEUDO[return_width_artifact]: candidate call-output artifact: verify return width, clobbers, or x87 state */
      if (CONCAT31(extraout_var,bVar1) != 0) {
        *param_2 = uVar3;
        iVar2 = iVar2 + 1;
        param_2 = param_2 + 1;
      }
      uVar3 = uVar3 + 1;
    } while ((int)uVar3 < 0x9b);
    return iVar2;
  }
  return 0;
}

// 004E5EB0 FUN_004e5eb0
#line 4 "decomp/ST.exe/functions/004E5EB0/decomp.c"
/* [STPrototypeApplier] Propagated parameter 0.
   Evidence: 004E2AD0 -> 004E5EB0 @ 004E2B05; /TLOBaseTy+0x24 */

void __stdcall st::fn_004E5EB0(byte *param_1,uint param_2)

{
  byte *pbVar1;

  if ((((-1 < (int)param_1) && ((int)param_1 < 8)) && (0 < (int)param_2)) && ((int)param_2 < 0x9b))
  {
    pbVar1 = (byte *)(STRecordByteAddress(g_packedRecords_A62x8, (int)param_1, 0x313) + (st::storage_bit_cast<int>(static_cast<uint32_t>(param_2 ^ 7)) >> 3));
    *pbVar1 = *pbVar1 | '\x01' << ((param_2 ^ 7) & 7);
  }
  return;
}

// 004E5F20 FUN_004e5f20
#line 4 "decomp/ST.exe/functions/004E5F20/decomp.c"
/* [STPrototypeApplier] Propagated parameter 0.
   Evidence: 004E2C30 -> 004E5F20 @ 004E2CED; /TLOBaseTy+0x24 | 004E3120 -> 004E5F20 @ 004E3147;
   /TLOBaseTy+0x24

   [STReturnSemanticsApplier] ignored_eax_void.
   Evidence: all observed direct callers ignore the return register (ignored=2, used=0), and
   decompilation contains no value return */

void __stdcall st::fn_004E5F20(byte *param_1,uint param_2)

{
  byte *pbVar1;

  if ((((-1 < (int)param_1) && ((int)param_1 < 8)) && (0 < (int)param_2)) && ((int)param_2 < 0x9b))
  {
    pbVar1 = (byte *)(STRecordByteAddress(g_packedRecords_A62x8, (int)param_1, 0x313) + (st::storage_bit_cast<int>(static_cast<uint32_t>(param_2 ^ 7)) >> 3));
    *pbVar1 = *pbVar1 & ~('\x01' << ((param_2 ^ 7) & 7));
  }
  return;
}

// 004E5F90 FUN_004e5f90
#line 4 "decomp/ST.exe/functions/004E5F90/decomp.c"
/* [STAbiConsistencyApplier] full_eax_return: return=/int Evidence: all observed callers consume
   full EAX (15), none consume AL/AX, and every RET path defines full EAX; sites=004BEA70 @ 004C0484
   -> TEST TEST EAX,EAX | 004BEA70 @ 004C0557 -> TEST TEST EAX,EAX | 004C7860 @ 004C7A0C -> TEST
   TEST EAX,EAX | 004E3200 @ 004E3313 -> TEST TEST EAX,EAX | 004E3200 @ 004E34C3 -> TEST TEST
   EAX,EAX | 004E5AF0 @ 004E5B16 -> TEST TEST EAX,EAX | 004E5B80 @ 004E5BA6 -> TEST TEST EAX,EAX |
   004E70F0 @ 004E71A0 -> TEST TEST EAX,EAX | 004E7230 @ 004E72F5 -> TEST TEST EAX,EAX | 004E75F0 @
   004E7672 -> TEST TEST EAX,EAX | 00516A40 @ 00516CB0 -> TEST TEST EAX,EAX | 00516A40 @ 00516E79 ->
   TEST TEST EAX,EAX | 0066ACC0 @ 0066F35F -> MOV MOV ESI,EAX | 0067B520 @ 0067B623 -> TEST TEST
   EAX,EAX | 0067B520 @ 0067B6CB -> TEST TEST EAX,EAX */

int __stdcall st::fn_004E5F90(int param_1,uint param_2)

{
  if ((((-1 < param_1) && (param_1 < 8)) && (0 < (int)param_2)) && ((int)param_2 < 0x9b)) {
    return (uint)((*(byte *)(STRecordByteAddress(g_packedRecords_A62x8, param_1, 0x313) + (st::storage_bit_cast<int>(static_cast<uint32_t>(param_2 ^ 7)) >> 3)) >>
                   ((param_2 ^ 7) & 7) & 1) != 0);
  }
  return 0;
}

// 004E6010 FUN_004e6010
#line 4 "decomp/ST.exe/functions/004E6010/decomp.c"
/* [STAbiConsistencyApplier] full_eax_return target=return:-1: return=/int Evidence: all observed
   callers consume full EAX (5), none consume AL/AX, and every RET path defines full EAX; generic
   void/unsized transport requires at least two callers; sites=00488890 @ 0048898D -> read as EAX on
   every CFG path | 004CE0F0 @ 004CE147 -> read as EAX on every CFG path | 004CF640 @ 004CF7E7 ->
   read as EAX on every CFG path | 004E6A80 @ 004E6ACE -> read as EAX on every CFG path | 004E6C20 @
   004E6C90 -> read as EAX on every CFG path

   [STPrototypeApplier] Propagated parameter 0.
   Evidence: 004CE0F0 -> 004E6010 @ 004CE147; /TLOBaseTy+0x24 | 004CF640 -> 004E6010 @ 004CF7E7;
   /TLOBaseTy+0x24 | 004E6C20 -> 004E6010 @ 004E6C90; STAllPlayersC::sub_004E6C20 parameter param_1
    */

int __stdcall st::fn_004E6010(byte *param_1,int param_2)

{
  if ((((-1 < (int)param_1) && ((int)param_1 < 8)) && (-1 < param_2)) && (param_2 < 0x6a)) {
    return *(int *)(param_2 * 4 + STRecordByteAddress(g_packedRecords_A62x8, (int)param_1, 0x593));
  }
  return 0;
}

// 004E6080 FUN_004e6080
#line 4 "decomp/ST.exe/functions/004E6080/decomp.c"
void __stdcall st::fn_004E6080(int param_1,int param_2,undefined4 param_3)

{
  if ((((-1 < param_1) && (param_1 < 8)) && (-1 < param_2)) && (param_2 < 0x6a)) {
    *(undefined4 *)(param_2 * 4 + STRecordByteAddress(g_packedRecords_A62x8, param_1, 0x593)) = param_3;
  }
  return;
}

// 004E60D0 FUN_004e60d0
#line 4 "decomp/ST.exe/functions/004E60D0/decomp.c"
undefined4 __stdcall st::fn_004E60D0(int param_1,int param_2)

{
  if ((((-1 < param_1) && (param_1 < 8)) && (0 < param_2)) && (param_2 < 0x9b)) {
    return *(undefined4 *)(param_2 * 4 + STRecordByteAddress(g_packedRecords_A62x8, param_1, 0x327));
  }
  return 0;
}

// 004E6140 FUN_004e6140
#line 4 "decomp/ST.exe/functions/004E6140/decomp.c"
/* [STAbiConsistencyApplier] full_eax_return target=return:-1: return=/int Evidence: all observed
   callers consume full EAX (14), none consume AL/AX, and every RET path defines full EAX; generic
   void/unsized transport requires at least two callers; sites=004BEA70 @ 004C0455 -> read as EAX on
   every CFG path | 004BEA70 @ 004C0528 -> read as EAX on every CFG path | 004C7860 @ 004C790D ->
   read as EAX on every CFG path | 004E2C30 @ 004E2C49 -> read as EAX on every CFG path | 004E2C30 @
   004E2E0D -> read as EAX on every CFG path | 004E3200 @ 004E32CC -> read as EAX on every CFG path
   | 004E3200 @ 004E3484 -> read as EAX on every CFG path | 004E5990 @ 004E59CF -> read as EAX on
   every CFG path | 004E5AF0 @ 004E5B2C -> read as EAX on every CFG path | 00516480 @ 00516742 ->
   read as EAX on every CFG path | 00516A40 @ 00516C60 -> read as EAX on every CFG path | 00516A40 @
   00516C7D -> read as EAX on every CFG path | 00516A40 @ 00516DEA -> read as EAX on every CFG path
   | 0067B520 @ 0067B67E -> read as EAX on every CFG path */

int __stdcall st::fn_004E6140(int param_1,int param_2)

{
  if ((((-1 < param_1) && (param_1 < 8)) && (0 < param_2)) && (param_2 < 0x9b)) {
    return (uint)*(byte *)(param_2 + STRecordByteAddress(g_packedRecords_A62x8, param_1, 0x73B));
  }
  return 0;
}

// 004E6190 FUN_004e6190
#line 4 "decomp/ST.exe/functions/004E6190/decomp.c"
/* [STAbiConsistencyApplier] ecx_context_register target=function:-1: prototype=undefined __stdcall
   FUN_004e6190(STAllPlayersC * context, int param_2, uint param_3) previous_return_type=/undefined
   Evidence: incoming ECX reaches only unadjusted __thiscall receivers of /STAllPlayersC;
   receiver_calls=1; exact RET purge=8 matches declared stack bytes=8; sites=004E61D7 ->
   STAllPlayersC::sub_004E6310 receiver=/STAllPlayersC */

void __stdcall st::fn_004E6190(STAllPlayersC *context,int param_2,uint param_3)

{
  uint *puVar1;
  uint uVar2;

  if ((((-1 < param_2) && (param_2 < 8)) && (0 < (int)param_3)) && ((int)param_3 < 0x9b)) {
    puVar1 = (uint *)(param_3 * 4 + STRecordByteAddress(g_packedRecords_A62x8, param_2, 0x327));
    uVar2 = *puVar1 + 1;
    *puVar1 = uVar2;
    /* ST_CALLSITE[004E61D7]: CALL 0x00402130; direct=00402130 STAllPlayersC::sub_004E6310 */
    st::fn_00402130(context,(byte *)param_2,param_3,uVar2);
  }
  return;
}

// 004E6210 FUN_004e6210
#line 4 "decomp/ST.exe/functions/004E6210/decomp.c"
void __stdcall st::fn_004E6210(int param_1,int param_2)

{
  if ((((-1 < param_1) && (param_1 < 8)) && (0 < param_2)) && (param_2 < 0x9b)) {
    *(int *)(param_2 * 4 + STRecordByteAddress(g_packedRecords_A62x8, param_1, 0x327)) =
         *(int *)(param_2 * 4 + STRecordByteAddress(g_packedRecords_A62x8, param_1, 0x327)) + -1;
  }
  return;
}

// 004E6280 FUN_004e6280
#line 4 "decomp/ST.exe/functions/004E6280/decomp.c"
undefined4 __stdcall st::fn_004E6280(int param_1,uint param_2)

{
  int iVar1;

  if ((((-1 < param_1) && (param_1 < 8)) && (0 < (int)param_2)) && ((int)param_2 < 0x9b)) {
    iVar1 = st::fn_0040524F(param_1,param_2);
    if (iVar1 != 0) {
      st::fn_0040419C(param_1,param_2);
      return 1;
    }
    return 0;
  }
  return 0;
}

// 004E6680 FUN_004e6680
#line 4 "decomp/ST.exe/functions/004E6680/decomp.c"
void __stdcall st::fn_004E6680(int param_1)

{
  int iVar1;
  byte bVar2;
  int iVar3;
  int iVar4;
  int iVar5;
  int iVar6;
  byte *pbVar7;
  int local_8;

  /* ST_CALLSITE[004E6696]: CALL 0x004049b7; direct=004049B7 LookupRecordByte */
  bVar2 = st::fn_004049B7((char)param_1);
  local_8 = 0x42;
  iVar3 = bVar2 - 1;
  pbVar7 = &DAT_007c0dd4;
  do {

    iVar4 = st::fn_006B0FD0((int)(g_bitset_008013F0 + iVar3 * 4));

    if (((iVar4 != 0) || (iVar4 = st::fn_006B0FD0((int)(g_bitset_008013B0 + iVar3 * 4)), iVar4 != 0))
       && (iVar4 = 1, pbVar7[1] != 0)) {
      do {
        if (2 < iVar4) break;

        iVar5 = st::fn_0040186B(param_1,(uint)pbVar7[iVar4]);
        if (iVar5 == 0) goto LAB_004e6740;
        iVar5 = iVar4 + 1;
        iVar4 = iVar4 + 1;
      } while (pbVar7[iVar5] != 0);
      if (pbVar7[1] != 0) {
        *(undefined4 *)(STRecordByteAddress(g_packedRecords_A62x8, param_1, 0x593) + (uint)*pbVar7 * 4) = 1;
      }
    }
LAB_004e6740:
    pbVar7 = pbVar7 + 3;
    iVar4 = local_8 + -0x40;
    local_8 = local_8 + 1;
  } while (iVar4 < 0x29);
  local_8 = 0x32;
  do {

    iVar4 = st::fn_006B0FD0((int)(g_bitset_00801380 + iVar3 * 4));
    if (iVar4 != 0) {
      iVar5 = 1;
      iVar4 = iVar3 * 0x42 + -0x32 + local_8;
      if ((&DAT_007c0e4d)[iVar4 * 3] != '\0') {
        do {
          if (2 < iVar5) break;
          iVar1 = (iVar3 * 0x42 + -0x32 + local_8) * 3;

          iVar6 = st::fn_0040186B(param_1,(uint)(byte)(&DAT_007c0e4c)[iVar5 + iVar1]);
          if (iVar6 == 0) goto LAB_004e680d;
          iVar1 = iVar5 + iVar1;
          iVar5 = iVar5 + 1;
        } while ((&DAT_007c0e4d)[iVar1] != '\0');
        if ((&DAT_007c0e4d)[iVar4 * 3] != '\0') {
          *(undefined4 *)(STRecordByteAddress(g_packedRecords_A62x8, param_1, 0x593) + (uint)(byte)(&DAT_007c0e4c)[iVar4 * 3] * 4) =
               1;
        }
      }
    }
LAB_004e680d:
    local_8 = local_8 + 1;
    if (0x73 < local_8) {
      return;
    }
  } while( true );
}

// 004E68A0 FUN_004e68a0
#line 4 "decomp/ST.exe/functions/004E68A0/decomp.c"
/* [STReturnSemanticsApplier] ignored_eax_void.
   Evidence: all observed direct callers ignore the return register (ignored=2, used=0), and
   decompilation contains no value return

   [STPrototypeApplier] Propagated parameter 0.
   Evidence: 004E68A0 -> 004E5C40 @ 004E69AF */

void __stdcall st::fn_004E68A0(byte *param_1,undefined1 *param_2,uint param_3,undefined4 *param_4)

{
  int param_3_after_write;

  int *piVar1;
  undefined *puVar2;
  byte bVar3;
  bool bVar4;
  byte uVar5;
  /* ST_PSEUDO[return_width_artifact]: candidate call-output artifact: verify return width, clobbers, or x87 state */
  undefined3 extraout_var;
  int iVar6;
  int iVar7;
  /* ST_PSEUDO[return_width_artifact]: candidate call-output artifact: verify return width, clobbers, or x87 state */
  undefined3 extraout_var_00;
  int iVar8;
  byte *puVar9;
  int *piVar10;

  memset(param_4, 0, 0x1e); /* compiler bulk-zero initialization */
  /* ST_CALLSITE[004E68C2]: CALL 0x004049b7; direct=004049B7 LookupRecordByte */
  bVar3 = st::fn_004049B7((char)param_1);
  iVar8 = bVar3 - 1;
  bVar4 = st::fn_00403396(param_1,(uint)param_2);
  /* ST_PSEUDO[return_width_artifact]: candidate call-output artifact: verify return width, clobbers, or x87 state */
  if (CONCAT31(extraout_var,bVar4) == 0) {
    piVar1 = reinterpret_cast<int *>((&PTR_DAT_007c0dc8)[iVar8]);
    puVar9 = (undefined1 *)*piVar1;
    if (puVar9 != nullptr) {
      iVar6 = 0;
      piVar10 = piVar1;
      while ((puVar9 != param_2 || (((byte *)piVar10)[1] != param_3))) {
        puVar9 = STField<undefined1 *>(piVar10,0x19);
        piVar10 = (int *)((int)piVar10 + 0x19);
        iVar6 = iVar6 + 1;
        if (puVar9 == nullptr) {
          return;
        }
      }
      param_3_after_write = 0; /* compiler stack-slot lifetime split */
      if (*(int *)(iVar6 * 0x19 + 5 + (int)piVar1) != 0) {
        auto param_2_after_write = (undefined1 *)((int)param_4 + 5); /* compiler stack-slot lifetime split */
        iVar6 = iVar6 * 0x19 + 5;
        do {
          if (3 < (int)param_3_after_write) {
            return;
          }
          puVar2 = reinterpret_cast<undefined *>((&PTR_DAT_007c0dc8)[iVar8]);
          bVar3 = puVar2[iVar6 + 4];
          iVar7 = st::fn_0040186B((int)param_1,*(int *)(puVar2 + iVar6));
          if (iVar7 < (int)(uint)bVar3) {
            *(uint *)(param_2_after_write + -5) = (uint)CONCAT12(bVar3,*(undefined2 *)(puVar2 + iVar6));
            /* ST_CALLSITE[004E6993]: CALL 0x004049b7; direct=004049B7 LookupRecordByte */
            bVar3 = st::fn_004049B7((char)param_1);
            param_2_after_write[-1] = bVar3;
            bVar4 = st::fn_00403396(param_1,*(uint *)((&PTR_DAT_007c0dc8)[iVar8] + iVar6));
            /* ST_PSEUDO[return_width_artifact]: candidate call-output artifact: verify return width, clobbers, or x87 state */
            if ((CONCAT31(extraout_var_00,bVar4) == 0) ||
               (iVar7 = st::fn_0040186B((int)param_1,*(int *)((&PTR_DAT_007c0dc8)[iVar8] + iVar6)
                                          ),
               iVar7 != (byte)(&PTR_DAT_007c0dc8)[iVar8][iVar6 + 4] - 1)) {
              uVar5 = 0;
            }
            else {
              uVar5 = 1;
            }
            *param_2_after_write = uVar5;
            param_2_after_write = param_2_after_write + 6;
          }
          iVar6 = iVar6 + 5;
          param_3_after_write = param_3_after_write + 1;
        } while (*(int *)((&PTR_DAT_007c0dc8)[iVar8] + iVar6) != 0);
      }
    }
  }
  return;
}

// 004E6A80 FUN_004e6a80
#line 1 "decomp/ST.exe/functions/004E6A80/decomp.c"

/* [STPrototypeApplier] Propagated parameter 0.
   Evidence: 004C7860 -> 004E6A80 @ 004C7894; /TLOBaseTy+0x24 */

int __stdcall st::fn_004E6A80(byte *param_1,int param_2)

{
  byte *pbVar1;
  int iVar2;
  int iVar3;
  int iVar4;

  if (((((int)param_1 < 0) || (7 < (int)param_1)) || (param_2 < 1)) || (0x28 < param_2)) {
    return 0;
  }
  pbVar1 = (byte *)&DAT_007c0dd1 + param_2 * 3;
  iVar4 = 0;
  iVar3 = 1;
  if (*pbVar1 != 0) {
    while (iVar4 < 3) {
      if (iVar4 == 0) {

        iVar3 = st::fn_0040571D(param_1,(uint)*pbVar1);
      }
      else {

        iVar3 = st::fn_0040186B((int)param_1,(uint)pbVar1[iVar4]);
      }
      if (iVar3 == 0) {
        return 0;
      }
      iVar2 = iVar4 + param_2 * 3;
      iVar4 = iVar4 + 1;
      if ((&DAT_007c0dd2)[iVar2] == '\0') {
        return iVar3;
      }
    }
  }
  return iVar3;
}

// 004E6B40 FUN_004e6b40
#line 4 "decomp/ST.exe/functions/004E6B40/decomp.c"
/* [STPrototypeApplier] Propagated parameter 0.
   Evidence: 004E6B40 -> 004E5C40 @ 004E6BC4
   [STAbiConsistencyApplier] machine_parameter_pointer_role target=parameter:1: parameter=/void *32
   Evidence: generic machine-word parameter reaches only unscaled address bases: direct_reads=2,
   pointer_dereferences=4, scalar_uses=0; sites=004E6B6F dereference: MOV AL,byte ptr [EBX + EBX*0x2
   + 0x7c0dd2] | 004E6B95 dereference: MOV CL,byte ptr [EBX + EDI*0x1] | 004E6BA9 dereference: MOV
   AL,byte ptr [EBX + EDI*0x1] | 004E6BCF dereference: MOV AL,byte ptr [EBX + EDI*0x1 + 0x1] */

void __stdcall st::fn_004E6B40(byte *param_1,void *param_2,uint *param_3)

{
  char cVar1;
  int iVar2;
  byte bVar3;
  bool bVar4;
  int iVar6;
  int iVar5;
  int iVar7;

  memset(param_3, 0, 0x1e); /* compiler bulk-zero initialization */
  iVar7 = 0;

  iVar6 = st::fn_0040413D(param_1,(int)param_2);
  if (iVar6 == 0) {
    cVar1 = (&DAT_007c0dd2)[(int)param_2 * 3];
    for (iVar7 = 1; (cVar1 != '\0' && (iVar7 < 3)); iVar7 = iVar7 + 1) {
      iVar2 = (int)param_2 * 3;

      iVar5 = st::fn_0040186B((int)param_1,(uint)(byte)(&DAT_007c0dd1)[iVar7 + iVar2]);
      if (iVar5 == 0) {
        *param_3 = (uint)(byte)(&DAT_007c0dd1)[iVar7 + iVar2];
        /* ST_CALLSITE[004E6BB2]: CALL 0x004049b7; direct=004049B7 LookupRecordByte */
        bVar3 = st::fn_004049B7((char)param_1);
        ((byte *)param_3)[1] = bVar3;
        bVar4 = st::fn_00403396(param_1,*param_3);
        STField<bool>(param_3,5) = bVar4;
        param_3 = (uint *)((int)param_3 + 6);
      }
      cVar1 = (&DAT_007c0dd2)[iVar7 + iVar2];
    }
  }
  return;
}

// 004E6D00 FUN_004e6d00
#line 4 "decomp/ST.exe/functions/004E6D00/decomp.c"
/* [STPrototypeApplier] Propagated parameter 0.
   Evidence: 004E6D00 -> 004E5C40 @ 004E6DAA
   [STAbiConsistencyApplier] machine_parameter_pointer_role target=parameter:1: parameter=/void *32
   Evidence: generic machine-word parameter reaches only unscaled address bases: direct_reads=4,
   pointer_dereferences=3, scalar_uses=0; sites=004E6D54 dereference: MOV CL,byte ptr [EAX + EAX*0x2
   + 0x7c0e4d] | 004E6D92 dereference: MOV AL,byte ptr [ECX + EDI*0x1] | 004E6DB9 dereference: CMP
   byte ptr [EDX + EDI*0x1],0x0
   [STAbiConsistencyApplier] ecx_context_register target=function:-1: prototype=undefined __stdcall
   FUN_004e6d00(STAllPlayersC * context, byte * param_2, void * param_3, uint * param_4)
   previous_return_type=/undefined Evidence: incoming ECX reaches only unadjusted __thiscall
   receivers of /STAllPlayersC; receiver_calls=1; exact RET purge=12 matches declared stack
   bytes=12; sites=004E6D31 -> STAllPlayersC::sub_004E6C20 receiver=/STAllPlayersC */

void __stdcall st::fn_004E6D00(STAllPlayersC *context,byte *param_2,void *param_3,uint *param_4)

{
  char cVar1;
  byte bVar2;
  bool bVar3;
  int iVar5;
  int iVar4;
  int iVar6;
  int iVar8;

  memset(param_4, 0, 0x1e); /* compiler bulk-zero initialization */
  /* ST_CALLSITE[004E6D1D]: CALL 0x004049b7; direct=004049B7 LookupRecordByte */
  bVar2 = st::fn_004049B7((char)param_2);
  /* ST_CALLSITE[004E6D31]: CALL 0x0040469c; direct=0040469C STAllPlayersC::sub_004E6C20 */
  iVar5 = st::fn_0040469C(context,param_2,(int)param_3);
  if (iVar5 == 0) {
    iVar8 = 1;
    iVar6 = (int)param_3 + (bVar2 - 1) * 0x42 + -0x32;
    cVar1 = (&DAT_007c0e4d)[iVar6 * 3];
    while ((cVar1 != '\0' && (iVar8 < 3))) {

      iVar4 = st::fn_0040186B((int)param_2,(uint)(byte)(&DAT_007c0e4c)[iVar8 + iVar6 * 3]);
      if (iVar4 == 0) {
        *param_4 = (uint)(byte)(&DAT_007c0e4c)[iVar8 + iVar6 * 3];
        /* ST_CALLSITE[004E6D99]: CALL 0x004049b7; direct=004049B7 LookupRecordByte */
        bVar2 = st::fn_004049B7((char)param_2);
        ((byte *)param_4)[1] = bVar2;
        bVar3 = st::fn_00403396(param_2,*param_4);
        STField<bool>(param_4,5) = bVar3;
        param_4 = (uint *)((int)param_4 + 6);
      }
      iVar8 = iVar8 + 1;
      cVar1 = (&DAT_007c0e4c)[iVar8 + iVar6 * 3];
    }
  }
  return;
}

// 004E6E10 FUN_004e6e10
#line 4 "decomp/ST.exe/functions/004E6E10/decomp.c"
/* [STReturnSemanticsApplier] ignored_eax_void.
   Evidence: all observed direct callers ignore the return register (ignored=2, used=0, unknown=0),
   and decompilation contains no value return */

void __stdcall st::fn_004E6E10(int param_1,uint param_2,undefined4 *param_3,undefined4 *param_4)

{
  int iVar1;
  int iVar2;
  undefined *puVar3;
  int iVar4;
  int *piVar5;
  int iVar6;

  *param_3 = 0;
  *param_4 = 0;
  iVar4 = 0;
  iVar6 = 0;
  puVar3 = (undefined *)&DAT_007c0e4c + (param_1 + -1) * 0xc6;
  do {
    iVar2 = 1;
    if (puVar3[1] != '\0') {
      piVar5 = reinterpret_cast<int *>(param_3 + iVar4);
      do {
        if (2 < iVar2) break;
        if ((byte)puVar3[iVar2] == param_2) {
          iVar4 = iVar4 + 1;
          *piVar5 = iVar6 + 0x32;
          piVar5 = piVar5 + 1;
        }
        iVar1 = iVar2 + 1;
        iVar2 = iVar2 + 1;
      } while (puVar3[iVar1] != '\0');
    }
    iVar6 = iVar6 + 1;
    puVar3 = puVar3 + 3;
  } while (iVar6 < 0x42);
  iVar6 = 0;
  iVar4 = 0;
  do {
    iVar2 = 1;
    if ((&DAT_007c0dd5)[iVar4 * 3] != '\0') {
      piVar5 = reinterpret_cast<int *>(param_4 + iVar6);
      do {
        if (2 < iVar2) break;
        if ((byte)(&DAT_007c0dd4)[iVar2 + iVar4 * 3] == param_2) {
          iVar6 = iVar6 + 1;
          *piVar5 = iVar4 + 1;
          piVar5 = piVar5 + 1;
        }
        iVar1 = iVar2 + iVar4 * 3;
        iVar2 = iVar2 + 1;
      } while ((&DAT_007c0dd5)[iVar1] != '\0');
    }
    iVar4 = iVar4 + 1;
    if (0x27 < iVar4) {
      return;
    }
  } while( true );
}

// 004E6F00 FUN_004e6f00
#line 1 "decomp/ST.exe/functions/004E6F00/decomp.c"

int __stdcall st::fn_004E6F00(int param_1)

{
  byte bVar1;
  int iVar2;
  int iVar3;
  uint uVar4;
  int local_10;
  int local_c;
  int local_8;

  iVar3 = 0;
  local_10 = 0;
  local_c = 0;
  local_8 = 0;
  if ((-1 < param_1) && (param_1 < 8)) {
    /* ST_CALLSITE[004E6F24]: CALL 0x004049b7; direct=004049B7 LookupRecordByte */
    bVar1 = st::fn_004049B7((char)param_1);
    uVar4 = 0;
    do {
      if ((&PTR_DAT_007bfc04)[bVar1 - 1] + uVar4 != 0) {
        iVar2 = st::fn_0040186B(param_1,iVar3);
        if ((int)(uint)*(byte *)((int)&DAT_00798fd8 + iVar3) <= iVar2) {
          local_c = local_c + 1;
        }
        local_8 = local_8 + 1;
      }
      uVar4 = uVar4 + 0x9b;
      iVar3 = iVar3 + 1;
    } while (uVar4 < 0x5dd9);
    if (local_8 != 0) {
      local_8 = (local_c * 100) / local_8;
      if (local_8 < 0x65) {
        return local_8;
      }
      local_10 = 100;
    }
    return local_10;
  }
  return 0;
}

// 004E70F0 FUN_004e70f0
#line 4 "decomp/ST.exe/functions/004E70F0/decomp.c"
/* [STAbiConsistencyApplier] stack_parameter_scalar_role target=parameter:2: parameter=/int
   Evidence: generic pointer has a scalar-only incoming lifetime before its first slot overwrite:
   frame_offset=0xc, direct_reads=1, scalar_operations=2, signed_comparisons=2, unsigned_bounds=0,
   pointer_dereferences=0, slot_reused=false; sites=004E710E incoming load: MOV ESI,dword ptr [EBP +
   0xc] | 004E7147 scalar operation: LEA ECX,[ESI + EAX*0x2] | 004E7164 scalar operation: LEA
   ESI,[EAX + EAX*0x8] */

void __stdcall st::fn_004E70F0(int param_1,int param_2,int param_3,uint *param_4)

{
  int param_1_after_write;

  int *piVar1;
  int iVar2;
  int iVar3;
  byte bVar4;
  int iVar5;
  uint *puVar6;

  iVar3 = param_1;
  if ((((-1 < param_1) && (param_1 < 8)) && (-1 < param_2)) && (param_2 < 3)) {
    *param_4 = 0xffffffff;
    *(undefined4 *)param_3 = 0xffffffff;
    /* ST_CALLSITE[004E7135]: CALL 0x004049b7; direct=004049B7 LookupRecordByte */
    bVar4 = st::fn_004049B7((char)param_1);
    param_1_after_write = 0; /* compiler stack-slot lifetime split */
    iVar2 = param_2 + (bVar4 - 1) * 3;
    if (0 < *(int *)(&DAT_007995bc + iVar2 * 0x195)) {
      puVar6 = reinterpret_cast<uint *>((&DAT_007995bc + iVar2 * 0x195));
      while (param_1_after_write < 0x51) {
        iVar5 = st::fn_0040186B(iVar3,*puVar6);
        if (((iVar5 < (int)(uint)(byte)puVar6[1]) &&
            (iVar5 = st::fn_0040524F(iVar3,*puVar6), iVar5 != 0)) &&
           (iVar5 = st::fn_00401E1F(iVar3,*puVar6), iVar5 == 0)) {
          iVar3 = iVar2 * 0x51 + param_1_after_write;
          *(undefined4 *)param_3 = *(undefined4 *)(&DAT_007995bc + iVar3 * 5);
          *param_4 = (uint)(byte)(&DAT_007995c0)[iVar3 * 5];
          return;
        }
        piVar1 = (int *)((int)puVar6 + 5);
        puVar6 = (uint *)((int)puVar6 + 5);
        param_1_after_write = param_1_after_write + 1;
        if (*piVar1 < 1) {
          return;
        }
      }
    }
  }
  return;
}

// 004E7230 FUN_004e7230
#line 4 "decomp/ST.exe/functions/004E7230/decomp.c"
void __stdcall st::fn_004E7230(int param_1,int param_2,undefined4 *param_3,undefined4 *param_4)

{
  int param_1_after_write;
  int param_2_after_write;

  int *piVar1;
  int iVar2;
  byte bVar3;
  int iVar4;
  int iVar5;
  int local_EAX_197;
  int iVar6;
  uint *puVar7;

  iVar4 = param_2;
  iVar2 = param_1;
  memset(param_3, 0, 0x1c); /* compiler bulk-zero initialization */
  iVar6 = 0;
  memset(param_4, 0, 0x1c); /* compiler bulk-zero initialization */
  if ((((-1 < param_1) && (param_1 < 8)) && (-1 < param_2)) && (param_2 < 3)) {
    /* ST_CALLSITE[004E727F]: CALL 0x004049b7; direct=004049B7 LookupRecordByte */
    bVar3 = st::fn_004049B7((char)param_1);
    param_1_after_write = 0; /* compiler stack-slot lifetime split */
    param_2_after_write = 0; /* compiler stack-slot lifetime split */
    iVar4 = iVar4 + (bVar3 - 1) * 3;
    if (0 < *(int *)(&DAT_007995bc + iVar4 * 0x195)) {
      puVar7 = reinterpret_cast<uint *>((&DAT_007995bc + iVar4 * 0x195));
      iVar4 = (int)param_3 - (int)param_4;
      do {
        if (0x50 < param_1_after_write) {
          return;
        }
        iVar6 = st::fn_0040186B(iVar2,*puVar7);
        if (((iVar6 < (int)(uint)(byte)puVar7[1]) &&
            (iVar5 = st::fn_0040524F(iVar2,*puVar7), iVar5 != 0)) &&
           (local_EAX_197 = st::fn_00401E1F(iVar2,*puVar7), local_EAX_197 == 0)) {
          *(uint *)(iVar4 + (int)param_4) = *puVar7;
          *param_4 = (uint)(byte)puVar7[1];
          param_2_after_write = param_2_after_write + 1;
          param_4 = param_4 + 1;
          if (6 < param_2_after_write) {
            return;
          }
        }
        piVar1 = (int *)((int)puVar7 + 5);
        puVar7 = (uint *)((int)puVar7 + 5);
        param_1_after_write = param_1_after_write + 1;
      } while (0 < *piVar1);
    }
  }
  return;
}

// 004E7390 FUN_004e7390
#line 4 "decomp/ST.exe/functions/004E7390/decomp.c"
/* [STPrototypeApplier] Propagated parameter 0.
   Evidence: 004E7390 -> 004E6310 @ 004E755C
   [STAbiConsistencyApplier] ecx_context_register target=function:-1: prototype=undefined __stdcall
   FUN_004e7390(STAllPlayersC * context, byte * param_2, uint param_3, uint param_4, int param_5)
   previous_return_type=/undefined Evidence: incoming ECX reaches only unadjusted __thiscall
   receivers of /STAllPlayersC; receiver_calls=1; exact RET purge=16 matches declared stack
   bytes=16; sites=004E755C -> STAllPlayersC::sub_004E6310 receiver=/STAllPlayersC */

void __stdcall st::fn_004E7390(STAllPlayersC *context,byte *param_2,uint param_3,uint param_4,int param_5)

{
  int *piVar1;
  bool bVar2;
  byte bVar3;
  int *piVar4;
  int iVar5;
  uint uVar6;
  int *piVar7;
  int *piVar8;
  int iVar9;
  int iVar10;
  uint *puVar11;
  uint *puVar12;
  uint **ppuVar13;
  uint *puVar14;
  int iVar15;
  int local_20;
  int local_1c;
  int local_14;
  int *local_10;
  int local_c;
  char *local_8;

  if ((-1 < (int)param_2) && ((int)param_2 < 8)) {
    /* ST_CALLSITE[004E73B1]: CALL 0x004049b7; direct=004049B7 LookupRecordByte */
    bVar3 = st::fn_004049B7((char)param_2);
    ppuVar13 = &PTR_00801020;
    for (iVar5 = 0xc3; iVar5 != 0; iVar5 = iVar5 + -1) {
      *ppuVar13 = nullptr;
      ppuVar13 = ppuVar13 + 1;
    }
    memset(&DAT_00800bd0, 0, 0x30c); /* compiler bulk-zero initialization */
    STPiece<0,1>(DAT_00800bd4) = (undefined1)param_4;
    iVar5 = 0;
    DAT_00800bd0 = param_3;
    iVar10 = 1;
    local_20 = 0;
    local_1c = 0;
    iVar9 = 0;
    do {
      iVar15 = iVar9;
      if (iVar10 != 0) {
        iVar15 = iVar9 + iVar10;
        if (0x9a < iVar15) {
          return;
        }
        puVar11 = &DAT_00800bd0;
        puVar14 = (undefined4 *)((int)&PTR_00801020 + iVar9 * 5);
        for (uVar6 = st::storage_bit_cast<uint>(static_cast<uint32_t>(iVar10 * 5)) >> 2; uVar6 != 0; uVar6 = uVar6 - 1) {
          *puVar14 = *puVar11;
          puVar11 = puVar11 + 1;
          puVar14 = puVar14 + 1;
        }
        for (uVar6 = iVar10 * 5 & 3; uVar6 != 0; uVar6 = uVar6 - 1) {
          *(undefined1 *)puVar14 = *(undefined1 *)puVar11;
          puVar11 = (undefined4 *)((int)puVar11 + 1);
          puVar14 = (undefined4 *)((int)puVar14 + 1);
        }
        iVar10 = 0;
        iVar5 = iVar9;
        local_20 = iVar15;
        local_1c = iVar9;
      }
      bVar2 = false;
      if (iVar15 <= iVar5) break;
      local_8 = (char *)&DAT_00801024 + iVar5 * 5;
      piVar1 = reinterpret_cast<int *>((&PTR_DAT_007c0dc8)[bVar3 - 1]);
      local_14 = iVar5;
      do {
        if (*piVar1 != 0) {
          local_10 = (int *)((int)piVar1 + 5);
          iVar9 = *(int *)(local_8 + -4);
          piVar8 = piVar1;
          do {
            if (((*piVar8 == iVar9) &&
                (piVar7 = (int *)((int)piVar8 + 5), (char)piVar8[1] == *local_8)) &&
               (local_c = 0, *local_10 != 0)) {
              piVar4 = (int *)((int)&DAT_00800bd0 + iVar10 * 5);
              do {
                if (3 < local_c) break;
                iVar10 = iVar10 + 1;
                *piVar4 = *piVar7;
                ((char *)piVar4)[1] = (char)piVar7[1];
                bVar2 = true;
                if (0x800ed6 < (int)piVar4 + 5) {
                  return;
                }
                piVar7 = (int *)((int)piVar7 + 5);
                local_c = local_c + 1;
                piVar4 = (int *)((int)piVar4 + 5);
              } while (*piVar7 != 0);
            }
            piVar8 = (int *)((int)piVar8 + 0x19);
            local_10 = (int *)((int)local_10 + 0x19);
            iVar5 = local_1c;
            iVar15 = local_20;
          } while (*piVar8 != 0);
        }
        local_14 = local_14 + 1;
        local_8 = local_8 + 5;
      } while (local_14 < iVar15);
      iVar9 = iVar15;
    } while (bVar2);
    if (-1 < iVar15 + -1) {
      puVar12 = (uint *)((int)&PTR_00801020 + (iVar15 + -1) * 5);
      do {
        if (((param_5 != 0) || (*puVar12 != param_3)) || ((byte)puVar12[1] != param_4)) {
          /* ST_CALLSITE[004E755C]: CALL 0x00402130; direct=00402130 STAllPlayersC::sub_004E6310 */
          st::fn_00402130(context,param_2,*puVar12,(uint)(byte)puVar12[1]);
        }
        puVar12 = (uint *)((int)puVar12 + -5);
        iVar15 = iVar15 + -1;
      } while (iVar15 != 0);
    }
  }
  return;
}

// 004E76E0 FUN_004e76e0
#line 4 "decomp/ST.exe/functions/004E76E0/decomp.c"
/* [STPrototypeApplier] Propagated parameter 2.
   Evidence: 004E7D70 -> 004E76E0 @ 004E7DB9; zero-filled partial register load at 004E7DAF */

undefined4 __stdcall st::fn_004E76E0(int param_1,uint *param_2,byte param_3)

{
  int *piVar1;
  byte bVar2;
  uint *puVar3;
  byte bVar4;
  byte *pbVar5;
  int iVar6;
  int iVar7;
  uint *puVar8;
  uint *puVar9;
  int *piVar10;
  uint **ppuVar11;
  uint *local_c;

  if ((param_1 < 0) || (7 < param_1)) {
    return 0;
  }
  /* ST_CALLSITE[004E7701]: CALL 0x004049b7; direct=004049B7 LookupRecordByte */
  bVar4 = st::fn_004049B7((char)param_1);
  ppuVar11 = &PTR_00801020;
  for (iVar7 = 0xc3; iVar7 != 0; iVar7 = iVar7 + -1) {
    *ppuVar11 = nullptr;
    ppuVar11 = ppuVar11 + 1;
  }
  PTR_00801020 = param_2;
  DAT_00801024 = param_3;
  do {
    /* ST_PSEUDO[stack_slot_reuse]: compiler reused a dead incoming argument slot; split the post-write lifetime into a local variable */
    auto _param_3 = 0;
    memset(&DAT_00800bd0, 0, 0x30c); /* compiler bulk-zero initialization */
    if (PTR_00801020 == nullptr) {
      return 0;
    }
    auto param_2_after_write = reinterpret_cast<uint *>(&PTR_00801020); /* compiler stack-slot lifetime split */
    do {
      st::fn_00402F27(param_1,*param_2_after_write,(uint)(byte)param_2_after_write[1]);
      pbVar5 = &DAT_007c0dd4;
      do {
        bVar2 = pbVar5[1];
        iVar7 = 1;
        while( true ) {
          if ((bVar2 == 0) || (2 < iVar7)) goto LAB_004e77b8;
          if ((uint)pbVar5[iVar7] == *param_2_after_write) break;
          bVar2 = pbVar5[iVar7 + 1];
          iVar7 = iVar7 + 1;
        }
        *(undefined4 *)(STRecordByteAddress(g_packedRecords_A62x8, param_1, 0x593) + (uint)*pbVar5 * 4) = 0;
LAB_004e77b8:
        pbVar5 = pbVar5 + 3;
      } while ((int)pbVar5 < 0x7c0e4c);
      iVar7 = 0x42;
      pbVar5 = (byte *)&DAT_007c0e4c + (bVar4 - 1) * 0xc6;
      do {
        bVar2 = pbVar5[1];
        iVar6 = 1;
        while( true ) {
          if ((bVar2 == 0) || (2 < iVar6)) goto LAB_004e7823;
          if ((uint)pbVar5[iVar6] == *param_2_after_write) break;
          bVar2 = pbVar5[iVar6 + 1];
          iVar6 = iVar6 + 1;
        }
        *(undefined4 *)(STRecordByteAddress(g_packedRecords_A62x8, param_1, 0x593) + (uint)*pbVar5 * 4) = 0;
LAB_004e7823:
        pbVar5 = pbVar5 + 3;
        iVar7 = iVar7 + -1;
      } while (iVar7 != 0);
      puVar8 = reinterpret_cast<uint *>((&PTR_DAT_007c0dc8)[bVar4 - 1]);
      if (*puVar8 != 0) {
        piVar10 = (int *)((int)puVar8 + 5);
        local_c = (uint *)((int)&DAT_00800bd0 + _param_3 * 5);
        do {
          iVar7 = *piVar10;
          iVar6 = 0;
          puVar3 = puVar8;
          while( true ) {
            if ((iVar7 == 0) || (3 < iVar6)) goto LAB_004e789c;
            if ((STField<uint>(puVar3,5) == *param_2_after_write) &&
               (STField<char>(puVar3,9) == (char)param_2_after_write[1])) break;
            iVar7 = STField<int>(puVar3,10);
            iVar6 = iVar6 + 1;
            puVar3 = (uint *)((int)puVar3 + 5);
          }
          *local_c = *puVar8;
          ((char *)local_c)[1] = (char)puVar8[1];
          _param_3 = _param_3 + 1;
          local_c = (uint *)((int)local_c + 5);
LAB_004e789c:
          piVar1 = (int *)((int)puVar8 + 0x19);
          puVar8 = (uint *)((int)puVar8 + 0x19);
          piVar10 = (int *)((int)piVar10 + 0x19);
        } while (*piVar1 != 0);
      }
      param_2_after_write = (uint *)((int)param_2_after_write + 5);
    } while (*param_2_after_write != 0);
    if (_param_3 == 0) {
      return 0;
    }
    puVar9 = &DAT_00800bd0;
    ppuVar11 = &PTR_00801020;
    for (iVar7 = 0xc3; iVar7 != 0; iVar7 = iVar7 + -1) {
      *ppuVar11 = (uint *)*puVar9;
      puVar9 = puVar9 + 1;
      ppuVar11 = ppuVar11 + 1;
    }
  } while( true );
}

// 004E7980 FUN_004e7980
#line 4 "decomp/ST.exe/functions/004E7980/decomp.c"
/* [STPrototypeApplier] Propagated parameter 2.
   Evidence: 004E7E10 -> 004E7980 @ 004E7E63; zero-filled partial register load at 004E7E59 */

undefined4 __stdcall st::fn_004E7980(uint *param_1,int param_2,byte param_3)

{
  int param_2_after_write;

  int *piVar1;
  byte bVar2;
  undefined *puVar3;
  bool bVar4;
  uint *puVar5;
  byte bVar5;
  int iVar6;
  int iVar7;
  uint *puVar8;
  int iVar9;
  uint *puVar10;
  byte *pbVar11;
  int *piVar12;
  uint **ppuVar13;
  undefined4 *local_1c;
  int local_10;
  int local_c;

  puVar5 = param_1;
  if (((int)param_1 < 0) || (7 < (int)param_1)) {
    return 0;
  }
  /* ST_CALLSITE[004E79A1]: CALL 0x004049b7; direct=004049B7 LookupRecordByte */
  bVar5 = st::fn_004049B7((char)param_1);
  iVar6 = bVar5 - 1;
  ppuVar13 = &PTR_00801020;
  for (iVar9 = 0xc3; iVar9 != 0; iVar9 = iVar9 + -1) {
    *ppuVar13 = nullptr;
    ppuVar13 = ppuVar13 + 1;
  }
  PTR_00801020 = (uint *)param_2;
  DAT_00801024 = param_3;
  do {
    local_c = 0;
    memset(&DAT_00800bd0, 0, 0x30c); /* compiler bulk-zero initialization */
    iVar9 = 0;
    if (PTR_00801020 == nullptr) {
      return 0;
    }
    auto param_1_after_write = reinterpret_cast<uint *>(&PTR_00801020); /* compiler stack-slot lifetime split */
    do {
      st::fn_0040421E((int)puVar5,*param_1_after_write,(uint)(byte)param_1_after_write[1]);
      pbVar11 = &DAT_007c0dd4;
      do {
        bVar2 = pbVar11[1];
        for (iVar9 = 1; (bVar2 != 0 && (iVar9 < 3)); iVar9 = iVar9 + 1) {
          if ((*(byte *)(STRecordByteAddress(g_packedRecords_A62x8, (int)puVar5, 0x2EB) + ((int)(pbVar11[iVar9] ^ 7) >> 3)) >>
               ((pbVar11[iVar9] ^ 7) & 7) & 1) == 0) goto LAB_004e7a7f;
          bVar2 = pbVar11[iVar9 + 1];
        }
        *(undefined4 *)(STRecordByteAddress(g_packedRecords_A62x8, (int)puVar5, 0x593) + (uint)*pbVar11 * 4) = 1;
LAB_004e7a7f:
        pbVar11 = pbVar11 + 3;
      } while ((int)pbVar11 < 0x7c0e4c);
      param_2_after_write = 0x42; /* compiler stack-slot lifetime split */
      pbVar11 = (byte *)&DAT_007c0e4c + iVar6 * 0xc6;
      do {
        bVar2 = pbVar11[1];
        for (iVar9 = 1; (bVar2 != 0 && (iVar9 < 3)); iVar9 = iVar9 + 1) {
          if ((*(byte *)(STRecordByteAddress(g_packedRecords_A62x8, (int)puVar5, 0x2EB) + ((int)(pbVar11[iVar9] ^ 7) >> 3)) >>
               ((pbVar11[iVar9] ^ 7) & 7) & 1) == 0) goto LAB_004e7b13;
          bVar2 = pbVar11[iVar9 + 1];
        }
        *(undefined4 *)(STRecordByteAddress(g_packedRecords_A62x8, (int)puVar5, 0x593) + (uint)*pbVar11 * 4) = 1;
LAB_004e7b13:
        pbVar11 = pbVar11 + 3;
        param_2_after_write = param_2_after_write + -1;
      } while (param_2_after_write != 0);
      piVar12 = reinterpret_cast<int *>((&PTR_DAT_007c0dc8)[iVar6]);
      if (*piVar12 != 0) {
        /* ST_PSEUDO[stack_slot_reuse]: compiler reused a dead incoming argument slot; split the post-write lifetime into a local variable */
        auto _param_3 = 0;
        param_2_after_write = 5;
        local_1c = (undefined4 *)((int)&DAT_00800bd0 + local_c * 5);
        do {
          if ((*(uint *)((int)piVar12 + _param_3) == *param_1_after_write) &&
             (*(char *)((int)piVar12 + _param_3 + 4) == (char)param_1_after_write[1])) {
            bVar4 = true;
            local_10 = 0;
            iVar9 = _param_3;
            if (*(int *)((int)piVar12 + param_2_after_write) != 0) {
              do {
                if (3 < local_10) break;
                puVar3 = reinterpret_cast<undefined *>((&PTR_DAT_007c0dc8)[iVar6]);

                iVar7 = st::fn_0040186B((int)puVar5,*(int *)(puVar3 + iVar9 + 5));
                if (iVar7 < (int)(uint)(byte)puVar3[iVar9 + 9]) {
                  bVar4 = false;
                }
                iVar7 = iVar9 + 10;
                local_10 = local_10 + 1;
                iVar9 = iVar9 + 5;
              } while (*(int *)(puVar3 + iVar7) != 0);
              if (!bVar4) goto LAB_004e7bd3;
            }
            st::fn_0040419C((int)puVar5,*param_1_after_write);
          }
LAB_004e7bd3:
          iVar9 = 0;
          piVar12 = reinterpret_cast<int *>((&PTR_DAT_007c0dc8)[iVar6]);
          if (*(int *)((int)piVar12 + param_2_after_write) != 0) {
            puVar8 = (uint *)((int)piVar12 + _param_3 + 5);
            do {
              if (3 < iVar9) break;
              if ((*puVar8 == *param_1_after_write) && ((char)puVar8[1] == (char)param_1_after_write[1])) {
                *local_1c = *(undefined4 *)((int)piVar12 + _param_3);
                ((undefined1 *)local_1c)[1] = *(undefined1 *)((int)piVar12 + _param_3 + 4);
                local_c = local_c + 1;
                local_1c = (undefined4 *)((int)local_1c + 5);
                break;
              }
              piVar1 = (int *)((int)puVar8 + 5);
              puVar8 = (uint *)((int)puVar8 + 5);
              iVar9 = iVar9 + 1;
            } while (*piVar1 != 0);
          }
          param_2_after_write = param_2_after_write + 0x19;
          _param_3 = _param_3 + 0x19;
        } while (*(int *)((int)piVar12 + _param_3) != 0);
      }
      piVar12 = (int *)((int)param_1_after_write + 5);
      param_1_after_write = (uint *)((int)param_1_after_write + 5);
    } while (*piVar12 != 0);
    if (local_c == 0) {
      return 0;
    }
    puVar10 = &DAT_00800bd0;
    ppuVar13 = &PTR_00801020;
    for (iVar9 = 0xc3; iVar9 != 0; iVar9 = iVar9 + -1) {
      *ppuVar13 = (uint *)*puVar10;
      puVar10 = puVar10 + 1;
      ppuVar13 = ppuVar13 + 1;
    }
  } while( true );
}

// 004E7D70 FUN_004e7d70
#line 4 "decomp/ST.exe/functions/004E7D70/decomp.c"
undefined4 __stdcall st::fn_004E7D70(int param_1)

{
  byte bVar1;
  int *piVar2;
  int iVar3;

  if ((-1 < param_1) && (param_1 < 8)) {
    /* ST_CALLSITE[004E7D86]: CALL 0x004049b7; direct=004049B7 LookupRecordByte */
    bVar1 = st::fn_004049B7((char)param_1);
    piVar2 = reinterpret_cast<int *>((&PTR_DAT_007c0dc8)[bVar1 - 1]);
    if (*piVar2 != 0) {
      iVar3 = 0;
      do {
        if (*(int *)(iVar3 + 5 + (int)piVar2) == 0) {
          st::fn_00402AAE(param_1,*(uint **)(iVar3 + (int)piVar2),
                             *(byte *)(iVar3 + 4 + (int)piVar2));
        }
        piVar2 = reinterpret_cast<int *>((&PTR_DAT_007c0dc8)[bVar1 - 1]);
        iVar3 = iVar3 + 0x19;
      } while (*(int *)(iVar3 + (int)piVar2) != 0);
    }
    return 0;
  }
  return 0;
}

// 004E7E10 FUN_004e7e10
#line 4 "decomp/ST.exe/functions/004E7E10/decomp.c"
undefined4 __stdcall st::fn_004E7E10(uint *param_1)

{
  byte bVar1;
  int *piVar2;
  int iVar3;

  if ((-1 < (int)param_1) && ((int)param_1 < 8)) {
    st::fn_00405349((int)param_1);
    /* ST_CALLSITE[004E7E31]: CALL 0x004049b7; direct=004049B7 LookupRecordByte */
    bVar1 = st::fn_004049B7((char)param_1);
    piVar2 = reinterpret_cast<int *>((&PTR_DAT_007c0dc8)[bVar1 - 1]);
    if (*piVar2 != 0) {
      iVar3 = 0;
      do {
        if (*(int *)(iVar3 + 5 + (int)piVar2) == 0) {
          st::fn_0040534E(param_1,*(int *)(iVar3 + (int)piVar2),
                             *(byte *)(iVar3 + 4 + (int)piVar2));
        }
        piVar2 = reinterpret_cast<int *>((&PTR_DAT_007c0dc8)[bVar1 - 1]);
        iVar3 = iVar3 + 0x19;
      } while (*(int *)(iVar3 + (int)piVar2) != 0);
    }
    return 0;
  }
  return 0;
}

// 004E7EB0 FUN_004e7eb0
#line 1 "decomp/ST.exe/functions/004E7EB0/decomp.c"

void __stdcall st::fn_004E7EB0(int param_1,int param_2,int param_3)

{
  uint uVar1;

  uVar1 = g_playSystem_00802A38->field_00E4 + param_3;
  if ((uint)(&g_packedRecords_A62x8[param_1].field1987_0xa22)[param_2] < uVar1) {
    (&g_packedRecords_A62x8[param_1].field1987_0xa22)[param_2] = uVar1;
    (&g_packedRecords_A62x8[param_1].field2013_0xa42)[param_2] = 0;
  }
  return;
}

// 004E7FC0 FUN_004e7fc0
#line 1 "decomp/ST.exe/functions/004E7FC0/decomp.c"

int __stdcall st::fn_004E7FC0(int param_1)

{
  int iVar1;
  int iVar2;
  int *piVar3;
  int iVar4;
  int *piVar5;
  int *piVar6;

  piVar6 = reinterpret_cast<int *>(&DAT_0079a3fc);
  iVar2 = 0x54;
  piVar5 = reinterpret_cast<int *>(&DAT_0079a3fc);
  do {
    iVar1 = *piVar5;
    piVar3 = piVar6;
    for (iVar4 = 0; (iVar1 != 0 && (iVar4 < 0xf)); iVar4 = iVar4 + 1) {
      if (*piVar3 == param_1) {
        return iVar2;
      }
      piVar3 = piVar3 + 1;
      iVar1 = *piVar3;
    }
    piVar5 = piVar5 + 0xf;
    iVar2 = iVar2 + 1;
    piVar6 = piVar6 + 0xf;
  } while ((int)piVar5 < 0x79a565);
  return iVar2;
}

// 004E8030 FUN_004e8030
#line 1 "decomp/ST.exe/functions/004E8030/decomp.c"

/* [STPrototypeApplier] Propagated parameter 0.
   Evidence: 004845E0 -> 004E8030 @ 00485155; /STBoatC+0x6f7 | 004845E0 -> 004E8030 @ 00485672;
   /STBoatC+0x6f7 | 00488EE0 -> 004E8030 @ 00488F07; /STBoatC+0x6f7 | 004898C0 -> 004E8030 @
   004898F1; /STBoatC+0x6f7 */

int __stdcall st::fn_004E8030(STBoatC_field_06F7State param_1)

{
  int iVar1;
  uint *puVar2;
  int iVar3;

  if (((int)param_1 < 1) || (0x28 < (int)param_1)) {
    if (((int)param_1 < 0x32) || (0x73 < (int)param_1)) {
      return 0;
    }
    iVar3 = 0;
    puVar2 = g_bitset_00800FB0;
    while( true ) {
      iVar1 = st::fn_006B0FD0((int)puVar2);
      if (iVar1 != 0) break;
      puVar2 = puVar2 + 4;
      iVar3 = iVar3 + 1;
      if (0x800fdf < (int)puVar2) {
        return 0;
      }
    }
  }
  else {
    iVar3 = 0;
    puVar2 = g_bitset_00800F30;
    while( true ) {
      iVar1 = st::fn_006B0FD0((int)puVar2);
      if (iVar1 != 0) break;
      puVar2 = puVar2 + 4;
      iVar3 = iVar3 + 1;
      if (0x800f5f < (int)puVar2) {
        return 0;
      }
    }
  }
  return iVar3 + 1;
}

// 004E81B0 FUN_004e81b0
#line 4 "decomp/ST.exe/functions/004E81B0/decomp.c"
/* [STAbiConsistencyApplier] full_eax_return target=return:-1: return=/int Evidence: all observed
   callers consume full EAX (14), none consume AL/AX, and every RET path defines full EAX; generic
   void/unsized transport requires at least two callers; sites=004B0250 @ 004B02A0 -> read as EAX on
   every CFG path | 004B33D0 @ 004B5391 -> read as EAX on every CFG path | 004B9FA0 @ 004BA5AD ->
   read as EAX on every CFG path | 004B9FA0 @ 004BA5C5 -> read as EAX on every CFG path | 004C3C00 @
   004C3CAF -> read as EAX on every CFG path | 004C5350 @ 004C5543 -> read as EAX on every CFG path
   | 004C5F30 @ 004C5F52 -> read as EAX on every CFG path | 004C5F30 @ 004C5F7D -> read as EAX on
   every CFG path | 004C5F30 @ 004C5F9E -> read as EAX on every CFG path | 004C5F30 @ 004C5FCB ->
   read as EAX on every CFG path | 004CCC10 @ 004CCE4E -> read as EAX on every CFG path | 004CCC10 @
   004CCE66 -> read as EAX on every CFG path | 004E9CE0 @ 004EA1D5 -> read as EAX on every CFG path
   | 004E9CE0 @ 004EA1ED -> read as EAX on every CFG path */

int __cdecl st::fn_004E81B0(int param_1,int param_2,int param_3)

{
  int iVar1;
  int iVar2;

  iVar1 = param_3 + param_2 * 2;
  if (*(int *)(&DAT_00792568 + iVar1 * 4) == 0) {
    return *(int *)(&DAT_00792148 + iVar1 * 8);
  }

  iVar2 = st::fn_0040186B(param_1,*(int *)(&DAT_00792568 + iVar1 * 4));
  if (1 < iVar2) {
    return *(int *)(&DAT_00792148 + (iVar1 * 2 + 1) * 4);
  }
  return *(int *)(&DAT_00792148 + (iVar2 + iVar1 * 2) * 4);
}

// 004E8230 FUN_004e8230
#line 4 "decomp/ST.exe/functions/004E8230/decomp.c"
/* [STAbiConsistencyApplier] full_eax_return target=return:-1: return=/int Evidence: all observed
   callers consume full EAX (7), none consume AL/AX, and every RET path defines full EAX; generic
   void/unsized transport requires at least two callers; sites=004C3020 @ 004C3112 -> read as EAX on
   every CFG path | 004C3020 @ 004C32AB -> read as EAX on every CFG path | 004C3570 @ 004C382C ->
   read as EAX on every CFG path | 004C3570 @ 004C39AB -> read as EAX on every CFG path | 004DC260 @
   004DC332 -> read as EAX on every CFG path | 004DE4F0 @ 004DE5E5 -> read as EAX on every CFG path
   | 004DFC70 @ 004DFD2C -> read as EAX on every CFG path */

int __cdecl st::fn_004E8230(int param_1,int param_2,int param_3)

{
  int iVar1;
  int iVar2;

  iVar1 = param_3 + param_2 * 2;
  if (*(int *)(&DAT_007e0224 + iVar1 * 4) == 0) {
    return *(int *)(&DAT_007dfd30 + iVar1 * 8);
  }

  iVar2 = st::fn_0040186B(param_1,*(int *)(&DAT_007e0224 + iVar1 * 4));
  if (1 < iVar2) {
    return *(int *)(&DAT_007dfd30 + (iVar1 * 2 + 1) * 4);
  }
  return *(int *)(&DAT_007dfd30 + (iVar2 + iVar1 * 2) * 4);
}

// 004E82B0 FUN_004e82b0
#line 1 "decomp/ST.exe/functions/004E82B0/decomp.c"

void __stdcall st::fn_004E82B0(void)

{
  st::fn_006B0D60(g_bitset_00800F30,0x42,0x43,0x44,0x45,0x46,0x47,0x48,0x49,0x4a,0x4b,0x4c,0x4d,0x67,
                 0xffffffff);
  st::fn_006B0D60(g_bitset_00800F40,0x4e,0x4f,0x50,0x51,0x52,0x53,0x54,0x55,0x56,0x57,0x58,0x59,0x66,
                 0x68,0xffffffff);
  st::fn_006B0D60(g_bitset_00800F50,0x5a,0x5b,0x5c,0x5d,0x5e,0x5f,0x60,0x61,0x62,99,100,0x65,0x69,
                 0xffffffff);
  g_bitset_00801330[3] = g_bitset_00800F30[3] & 0xffffff7f;
  g_bitset_00801330[0] = g_bitset_00800F30[0];
  g_bitset_00801330[1] = g_bitset_00800F30[1];
  g_bitset_00801340[3] = g_bitset_00800F40[3] & 0xfffffeff;
  g_bitset_00801330[2] = g_bitset_00800F30[2];
  g_bitset_00801340[0] = g_bitset_00800F40[0];
  g_bitset_00801340[1] = g_bitset_00800F40[1];
  g_bitset_00801340[2] = g_bitset_00800F40[2];
  g_bitset_00801350[3] = g_bitset_00800F50[3] & 0xfffffdff;
  g_bitset_00801350[0] = g_bitset_00800F50[0];
  g_bitset_00801350[1] = g_bitset_00800F50[1];
  g_bitset_00801350[2] = g_bitset_00800F50[2];
  st::fn_006B0D60(g_bitset_008013F0,0x4e,0x4f,0x50,0x51,0x52,0x57,0x58,0x66,0xffffffff);
  st::fn_006B0D60(g_bitset_00801400,0x42,0x43,0x44,0x45,0x46,0x4b,0x4c,0xffffffff);
  st::fn_006B0D60(g_bitset_00801410,0xffffffff);
  st::fn_006B0D60(g_bitset_008013B0,0x56,0xffffffff);
  st::fn_006B0D60(g_bitset_008013C0,0x4a,0xffffffff);
  st::fn_006B0D60(g_bitset_008013D0,0xffffffff);
  st::fn_006B0D60(g_bitset_00800FB0,0,1,2,3,4,5,7,8,9,10,0xb,0x1d,0x1e,0x20,0xc,0xd,0xe,0xf,0x10,0x11
                 ,0x12,0x13,0x1f,0x3d,0xffffffff);
  st::fn_006B0D60(g_bitset_00800FC0,0,1,2,3,4,5,7,8,9,10,0xb,0x1d,0x1e,0x20,0x14,0x15,0x16,0x17,0x18,
                 0x19,0x1a,0x1b,0x1c,0xffffffff);
  st::fn_006B0D60(g_bitset_00800FD0,0x21,0x22,0x23,0x24,0x25,0x26,0x27,0x28,0x29,0x2a,0x2b,0x2c,0x2d,
                 0x2e,0x2f,0x30,0x31,0x32,0x33,0x34,0x35,0x36,0x37,0x38,0x39,0x3a,0x3b,0x3c,0x3e,
                 0x3f,0x40,0x41,0xffffffff);
  st::fn_006B0D60(g_bitset_00801380,0x14,0x15,0x16,0x17,0x18,0x19,0x1a,0x1b,0x1c,0xffffffff);
  st::fn_006B0D60(g_bitset_00801390,0xc,0xd,0xe,0xf,0x10,0x11,0x12,0x13,0x1f,0xffffffff);
  st::fn_006B0D60(g_bitset_008013A0,0xffffffff);
  st::fn_006B0D60(g_bitset_00801420,0x14,0xc,0x18,0xd,0x39,0x34,0xffffffff);
  st::fn_006B0D60(g_bitset_008013E0,0x10,0x19,0x1f,0x15,0x33,0x35,0x37,0x38,0x3f,0x36,0xffffffff);
  st::fn_006B0D60(g_bitset_00800EE0,0x1a,0xb,0x1b,0xf,0x3d,0x3b,0xffffffff);
  st::fn_006B0D60(g_bitset_00801490,0,3,0xe,0x17,0x21,0x22,0x23,0x24,0x25,0x26,0x27,0x28,0x2a,
                 0xffffffff);
  st::fn_006B0D60(g_bitset_00800F20,2,0x16,1,0x29,0x30,0xffffffff);
  st::fn_006B0D60(g_bitset_00800EF0,0x20,0x31,0x2d,0xffffffff);
  st::fn_006B0D60(g_bitset_00801430,7,0x1d,0x1e,8,9,0x2c,0x2e,0x2f,0x32,0xffffffff);
  st::fn_006B0D60(g_bitset_00801440,5,0x11,0x12,0x13,0x1c,0x3e,0x40,0x3a,0x41,0x3c,0xffffffff);
  st::fn_006B0D60(g_bitset_00800F60,10,4,0x2b,0xffffffff);
  st::fn_006B0D60(g_bitset_00801000,0x49,0x55,0x5b,0xffffffff);
  st::fn_006B0D60(g_bitset_00801010,0x4d,0x59,0x5a,0xffffffff);
  st::fn_006B0D60(g_bitset_00800F00,0x4b,0x51,0x4e,0x42,0x4f,0x43,0x44,0x50,0x5f,0x60,0x61,0xffffffff
                );
  st::fn_006B0D60(g_bitset_00801370,0x45,0x47,0x53,0x52,0x46,0x62,99,0x65,0xffffffff);
  st::fn_006B0D60(g_bitset_00800FA0,0x48,0x54,0x5c,0x5e,0xffffffff);
  st::fn_006B0D60(g_bitset_00800FF0,0x58,0x57,0x66,0x4c,0x5d,100,0xffffffff);
  st::fn_006B0D60(g_bitset_00801460,0x4a,0x56,0xffffffff);
  st::fn_006B0D60(g_bitset_00800FE0,0x67,0x68,0x69,0xffffffff);
  g_bitset_00801450[0] = g_bitset_00801010[0] | g_bitset_00801000[0] | g_bitset_00800FA0[0];
  g_bitset_00801450[2] = g_bitset_00800FA0[2] | g_bitset_00801010[2] | g_bitset_00801000[2];
  g_bitset_00801450[1] = g_bitset_00800FA0[1] | g_bitset_00801010[1] | g_bitset_00801000[1];
  g_bitset_00801450[3] = g_bitset_00800FA0[3] | g_bitset_00801010[3] | g_bitset_00801000[3];
  g_bitset_00800F10[0] = g_bitset_00800FF0[0] | g_bitset_00801370[0] | g_bitset_00800FE0[0];
  g_bitset_00800F10[2] = g_bitset_00800FE0[2] | g_bitset_00800FF0[2] | g_bitset_00801370[2];
  g_bitset_00801480[0] = g_bitset_00800F00[0];
  g_bitset_00800F10[3] = g_bitset_00800FE0[3] | g_bitset_00800FF0[3] | g_bitset_00801370[3];
  g_bitset_00801480[1] = g_bitset_00800F00[1];
  g_bitset_00801480[3] = g_bitset_00800F00[3];
  g_bitset_00800F10[1] = g_bitset_00800FE0[1] | g_bitset_00800FF0[1] | g_bitset_00801370[1];
  g_bitset_00801480[2] = g_bitset_00800F00[2];
  g_bitset_008014A0[0] = g_bitset_00800F20[0] | g_bitset_00801490[0] | g_bitset_00800F60[0];
  g_bitset_008014A0[2] = g_bitset_00800F60[2] | g_bitset_00800F20[2] | g_bitset_00801490[2];
  g_bitset_008014A0[1] = g_bitset_00800F60[1] | g_bitset_00800F20[1] | g_bitset_00801490[1];
  g_bitset_008014A0[3] = g_bitset_00800F60[3] | g_bitset_00800F20[3] | g_bitset_00801490[3];
  g_bitset_00800F80[0] = g_bitset_00801430[0] | g_bitset_00800EF0[0];
  g_bitset_00800F80[1] = g_bitset_00801430[1] | g_bitset_00800EF0[1];
  g_bitset_00800F80[2] = g_bitset_00801430[2] | g_bitset_00800EF0[2];
  g_bitset_00800F80[3] = g_bitset_00801430[3] | g_bitset_00800EF0[3];
  g_bitset_00800F90[0] = g_bitset_008013E0[0] | g_bitset_00801420[0];
  g_bitset_00800F90[1] = g_bitset_008013E0[1] | g_bitset_00801420[1];
  g_bitset_00800F90[2] = g_bitset_008013E0[2] | g_bitset_00801420[2];
  g_bitset_00800F90[3] = g_bitset_008013E0[3] | g_bitset_00801420[3];
  g_bitset_00801360[3] = g_bitset_00801440[3] | g_bitset_00800EE0[3];
  g_bitset_00801360[0] = g_bitset_00801440[0] | g_bitset_00800EE0[0];
  g_bitset_00801360[1] = g_bitset_00801440[1] | g_bitset_00800EE0[1];
  g_bitset_00801360[2] = g_bitset_00801440[2] | g_bitset_00800EE0[2];
  return;
}

// 004E8B10 FUN_004e8b10
#line 4 "decomp/ST.exe/functions/004E8B10/decomp.c"
/* [STAbiConsistencyApplier] full_eax_return target=return:-1: return=/int Evidence: all observed
   callers consume full EAX (5), none consume AL/AX, and every RET path defines full EAX; generic
   void/unsized transport requires at least two callers; sites=004845E0 @ 004851C1 -> read as EAX on
   every CFG path | 004845E0 @ 004856AE -> read as EAX on every CFG path | 004C21A0 @ 004C2483 ->
   read as EAX on every CFG path | 004C21A0 @ 004C255E -> read as EAX on every CFG path | 004EA530 @
   004EA5CA -> read as EAX on every CFG path */

int __thiscall st::fn_004E8B10(void *this,uint param_1)

{
  byte bVar1;
  int iVar3;
  int iVar2;
  uint uVar4;
  bool bVar5;

  uVar4 = param_1;
  if ((7 < param_1) ||
     ((g_playSystem_00802A38 != nullptr &&
      (7 < g_bulkInitializedRecords_008087C7[param_1].field_0022)))) {
    return 0;
  }
  /* ST_CALLSITE[004E8B44]: CALL dword ptr [EAX + 0x2c]; [STIndirectCallsiteApplier] exact slot 0x2C; mode=structural-presentation; signature=__thiscall;/undefined4;pointer:/void */
  iVar3 = STStructuralVirtualCall<undefined4>(this, 0x2C);
  if (iVar3 == 0x37) {
    if (param_1 == STField<uint>(this,0x24)) {
      return 1;
    }
    return 0;
  }
  /* ST_CALLSITE[004E8B63]: CALL dword ptr [EDX + 0x2c]; [STIndirectCallsiteApplier] exact slot 0x2C; mode=structural-presentation; signature=__thiscall;/undefined4;pointer:/void */
  iVar3 = STStructuralVirtualCall<undefined4>(this, 0x2C);
  if (iVar3 != 0x6c) {
    return 0;
  }

  iVar2 = st::fn_00404160(static_cast<RecoveredRecord_004E9930_E29CCD11 *>(this));
  if (iVar2 == 0) {
    return 0;
  }

  iVar3 = st::fn_0040186B(STField<int>(this,0x24),0x62);
  if (iVar3 == 0) {
    return 1;
  }
  param_1 = (uint)STField<byte>(this,0x24);
  if (DAT_00808a8f != '\0') {
    bVar5 = g_bulkInitializedRecords_008087C7[param_1].field_0023 !=
            g_bulkInitializedRecords_008087C7[uVar4 & 0xff].field_0023;
    goto LAB_004e8c3b;
  }
  if ((byte)uVar4 == STField<byte>(this,0x24)) {
LAB_004e8c30:
    iVar3 = 0;
  }
  else {
    uVar4 = uVar4 & 0xff;
    bVar1 = g_playerRelationMatrix[uVar4][param_1];
    if ((bVar1 == 0) && (g_playerRelationMatrix[param_1][uVar4] == 0)) {
      iVar3 = -2;
    }
    else if ((bVar1 == 1) && (g_playerRelationMatrix[param_1][uVar4] == 0)) {
      iVar3 = -1;
    }
    else if ((bVar1 == 0) && (g_playerRelationMatrix[param_1][uVar4] == 1)) {
      iVar3 = 1;
    }
    else {
      if ((bVar1 != 1) || (g_playerRelationMatrix[param_1][uVar4] != 1)) goto LAB_004e8c30;
      iVar3 = 2;
    }
  }
  bVar5 = iVar3 < 0;
LAB_004e8c3b:
  if (!bVar5) {
    return 1;
  }
  return 0;
}

// 004E8CC0 FUN_004e8cc0
#line 4 "decomp/ST.exe/functions/004E8CC0/decomp.c"
undefined4 __fastcall st::fn_004E8CC0(RecoveredRecordView_004E8DC0_419C0053 *param_1)

{
  uint uVar1;

  *(undefined4 *)&param_1->field_0x4d0 = 0;
  uVar1 = g_playSystem_00802A38->field_00E4;
  *(undefined4 *)&param_1->field_0x4e0 = 0;
  *(undefined4 *)&param_1->field_0x4f4 = 0;
  *(undefined4 *)&param_1->field_0x4f8 = 0;
  *(undefined4 *)&param_1->field_0x4fc = 0;
  *(uint *)&param_1->field_0x4d4 = uVar1;
  *(undefined4 *)&param_1->field_0x4d8 = 0xffff;
  if (((*(int *)&param_1->field_0x231 == 1) || (*(int *)&param_1->field_0x231 == 3)) &&
     (*(int *)&param_1->field_0x5ac == 0x6c)) {

    st::fn_0040107D(param_1);
  }
  return 0;
}

// 004E8D40 FUN_004e8d40
#line 4 "decomp/ST.exe/functions/004E8D40/decomp.c"
void __fastcall st::fn_004E8D40(RecoveredRecordView_004E8D40_4C38236A *param_1)

{
  int iVar1;
  RecoveredRecordView_004E8D40_4C38236A *local_8;

  if (*(int *)&param_1->field_0x5ac == 0x6c) {
    local_8 = param_1;
    if ((*(int *)&param_1->field_0x4f8 == 0) && (param_1->field_05D3 != 0)) {

      st::fn_0040107D(reinterpret_cast<RecoveredRecordView_004E8DC0_419C0053 *>(param_1));
    }
    if ((*(RecoveredRecordView_005EFAE0_855D930D **)&param_1->field_0x4f8 !=
         nullptr) && (param_1->field_061B == 0)) {

      iVar1 = st::fn_006E62D0
                        (g_playSystem_00802A38,
                         *(RecoveredRecordView_005EFAE0_855D930D **)&param_1->field_0x4f8,
                         reinterpret_cast<int *>(&local_8));
      if (iVar1 == 0) {
        param_1->field_061B = st::machine_word_boundary_cast<undefined4>(local_8);
      }
    }
  }
  return;
}

// 004E8DC0 FUN_004e8dc0
#line 4 "decomp/ST.exe/functions/004E8DC0/decomp.c"
undefined4 __fastcall st::fn_004E8DC0(RecoveredRecordView_004E8DC0_419C0053 *param_1)

{
  int iVar1_mg0;
  int iVar1;
  RecoveredRecordView_004E8DC0_419C0053 *local_8;

  if ((*(int *)&param_1->field_0x4f8 == 0) &&
     ((RecoveredRecordView_005EFAE0_855D930D *)param_1->field_05D3 !=
      0)) {
    local_8 = param_1;

    iVar1_mg0 = st::fn_006E62D0
                          (g_playSystem_00802A38,
                           (RecoveredRecordView_005EFAE0_855D930D *)param_1->field_05D3,
                           reinterpret_cast<int *>(&local_8));
    if (iVar1_mg0 == 0) {
      /* ST_CALLSITE[004E8DF4]: CALL dword ptr [EDX + 0x2c]; [STIndirectCallsiteApplier] exact slot 0x2C; mode=structural-presentation; signature=__thiscall;/undefined4;pointer:/void */
      iVar1 = STStructuralVirtualCall<undefined4>(local_8, 0x2C);
      if (iVar1 == 0x6c) {

        iVar1 = st::fn_00401BF9(local_8,reinterpret_cast<RecoveredRecord_004E9B10_29E30AA9 *>(param_1));
        if (iVar1 != 0) {
          *(int *)&param_1->field_0x4f8 = param_1->field_05D3;
          *(undefined4 *)&param_1->field_0x4fc = 1;
          param_1->field_061B = reinterpret_cast<int *>(local_8);
        }
      }
    }
  }
  return 0;
}

// 004E8E50 FUN_004e8e50
#line 4 "decomp/ST.exe/functions/004E8E50/decomp.c"
/* [STPrototypeApplier] Propagated parameter 3.
   Evidence: 004CAFC0 -> 004E8E50 @ 004CB180

   [STPrototypeApplier] Propagated parameter 4.
   Evidence: 004CAFC0 -> 004E8E50 @ 004CB180

   [STPrototypeRepairApplier] Propagated parameter 1.
   Evidence: 004CAFC0 -> 004E8E50 @ 004CB180 */

void __thiscall
st::fn_004E8E50(void *this,TLOBaseTy_sub_004CAFC0_param_1Enum param_1,int param_2,uint *param_3,
            uint *param_4)

{
  int iVar1;
  uint uVar3;
  int uVar2;
  int iVar4;

  /* ST_CALLSITE[004E8E65]: CALL 0x004049b7; direct=004049B7 LookupRecordByte */
  uVar2 = st::fn_004049B7(STField<char>(this,0x23d));
  uVar2 = (int)(byte)uVar2;
  iVar1 = STField<int>(this,0x245);
  iVar4 = uVar2 + -1;
  if (param_1 == CASE_C) {
    if (STField<int>(this,0x4f4) != 0) {
      *param_3 = *(uint *)((&PTR_DAT_007b8310)[iVar1] +
                          (param_2 + (iVar4 + STField<int>(this,0x235) * 3) * 4) * 8);
      *param_4 = *(uint *)((&PTR_DAT_007b8310)[iVar1] +
                          (param_2 + (iVar4 + STField<int>(this,0x235) * 3) * 4) * 8 + 4);
      return;
    }
    uVar3 = *(uint *)((&PTR_DAT_007b8310)[iVar1] +
                     (param_2 + (iVar4 + STField<int>(this,0x235) * 3) * 4) * 8);
    *param_4 = uVar3;
    *param_3 = uVar3;
  }
  else if ((0xc < (int)param_1) && ((int)param_1 < 0xf)) {
    *param_3 = *(uint *)((&PTR_DAT_007b5170)[iVar1] +
                        (param_2 + (iVar4 + STField<int>(this,0x235) * 3) * 4) * 8);
    *param_4 = *(uint *)((&PTR_DAT_007b5170)[iVar1] +
                        (param_2 + (iVar4 + STField<int>(this,0x235) * 3) * 4) * 8 + 4);
    return;
  }
  return;
}

// 004E8F90 FUN_004e8f90
#line 4 "decomp/ST.exe/functions/004E8F90/decomp.c"
undefined4 __fastcall st::fn_004E8F90(RecoveredRecordView_004E8F90_77A5C19A *param_1)

{
  if ((param_1->field_04D8 != 0xffff) && (param_1->field_04D8 = 0xffff, param_1->field_04E0 != 0)) {
    /* ST_CALLSITE[004E8FCB]: CALL 0x00401dd4; direct=00401DD4 TLOFakeTy::sub_004D0A80 */
    st::fn_00401DD4
              (g_tLOFake_00800BCC,param_1->field_04E4,param_1->field_04E8,param_1->field_04EC);
    param_1->field_04E0 = 0;
  }
  if (((param_1->field_04F8 != 0) && (param_1->field_04FC != 0)) &&
     (param_1->field_061B != nullptr)) {

    st::fn_00401F50(param_1->field_061B,reinterpret_cast<RecoveredRecord_004E9BB0_CD9D470B *>(param_1));
    param_1->field_04F8 = 0;
    param_1->field_04FC = 0;
  }
  return 0;
}

// 004E9050 FUN_004e9050
#line 4 "decomp/ST.exe/functions/004E9050/decomp.c"
undefined4 __fastcall st::fn_004E9050(TLOBaseTy *param_1)

{
  TLOBaseTy_field_04D0State TVar1;
  int uVar2;
  int iVar2;
  int iVar2_mg3;
  uint uVar3;
  byte *pbVar4;

  if (param_1->field_05AC != CASE_37) goto LAB_004e914a;
  /* ST_CALLSITE[004E906B]: CALL 0x004049b7; direct=004049B7 LookupRecordByte */
  uVar2 = st::fn_004049B7(*(char *)&param_1->field_0024);
  uVar2 = (int)(byte)uVar2;
  if (uVar2 == 1) {
    pbVar4 = param_1->field_0024;
    iVar2 = 0x21;
LAB_004e9090:

    iVar2 = st::fn_0040186B((int)pbVar4,iVar2);
    uVar3 = (uint)(iVar2 != 0);
  }
  else {
    if (uVar2 == 2) {
      pbVar4 = param_1->field_0024;
      iVar2 = 0x8c;
      goto LAB_004e9090;
    }
    uVar3 = 0;
  }
  if (((int)param_1->field_04D0 < 100) &&
     (st::storage_bit_cast<uint>(static_cast<uint32_t>((&DAT_0079a9fc)[uVar3])) / 100 + param_1->field_04D4 <= g_playSystem_00802A38->field_00E4)
     ) {
    TVar1 = param_1->field_04D0 + CASE_1;
    param_1->field_04D4 = g_playSystem_00802A38->field_00E4;
    param_1->field_04D0 = TVar1;
    if ((99 < (int)TVar1) && (param_1->field_04E0[5] == 0)) {
      param_1->field_04E0[5] = 1;
      /* ST_CALLSITE[004E9101]: CALL 0x00402cf7; direct=00402CF7 TLOBaseTy::RotateSpr */
      st::fn_00402CF7(param_1,1);
    }
  }
  if (((int)param_1->field_04D0 < 100) && (param_1->field_04E0[5] != 0)) {

    iVar2 = st::fn_004042AF(&param_1->field_01D5,'\f');
    if (iVar2 == param_1->field_01F5->field_01C4) {
      param_1->field_04E0[5] = 0;
      /* ST_CALLSITE[004E9145]: CALL 0x00402cf7; direct=00402CF7 TLOBaseTy::RotateSpr */
      st::fn_00402CF7(param_1,1);
    }
  }
LAB_004e914a:
  if (((param_1->field_05AC == CASE_6C) &&
      (param_1->field_061B != nullptr)) && (param_1->field_04E0[7] == 0))
  {

    iVar2_mg3 = st::fn_006E62D0
                          (g_playSystem_00802A38,
                           (RecoveredRecordView_005EFAE0_855D930D *)param_1->field_04E0[6],
                           nullptr);
    if (iVar2_mg3 != 0) {
      param_1->field_04E0[6] = 0;
      param_1->field_061B = nullptr;
    }
  }
  return 0;
}

// 004E91E0 FUN_004e91e0
#line 4 "decomp/ST.exe/functions/004E91E0/decomp.c"
/* [STPrototypeRepairApplier] Propagated parameter 1.
   Evidence: 00479600 -> 004E91E0 @ 004797EC

   [STReturnSemanticsApplier] machine_word_predicate.
   Evidence: every reachable RET is immediately dominated by an exact full-EAX definition of 0 or 1,
   and at least two resolved callers consume the machine word; machine CFG audit: used=3, ignored=0,
   unknown=0 */

int __thiscall st::fn_004E91E0(void *this,STBoatC *param_1)

{
  int iVar1;
  bool bVar2;
  short sVar3;
  int iVar4;
  int uVar6;
  int iVar5;
  uint uVar7;
  STBoatC_field_06F7State SVar8;
  dword dVar9;
  short sVar10;
  int iVar11;
  short sVar12;
  int iVar13;
  int iVar14;
  uint *puVar15;
  uint *puVar16;
  uint *puVar17;
  int *piVar18;

  if (STField<int>(this,0x5ac) == 0x6c) {

    iVar4 = st::fn_00404160(static_cast<RecoveredRecord_004E9930_E29CCD11 *>(this));
    if ((((iVar4 == 0) || (iVar13 = STField<int>(this,0x61b), iVar13 == 0)) ||
        (STField<int>(iVar13,0x20) != 1000)) ||
       ((STField<int>(iVar13,0x4D8) != 0xffff || (g_worldGrid.sizeZ + -1 <= STField<int>(iVar13,0x5B8)))
       )) {
      bVar2 = false;
    }
    else {
      bVar2 = true;
    }
  }
  else {
    /* ST_CALLSITE[004E924C]: CALL dword ptr [EDX + 0x2c] */
    dVar9 = param_1->sub_0045EEE0();
    /* ST_CALLSITE[004E9258]: CALL dword ptr [EAX + 0x2c] */
    if (((int)dVar9 < 1) || (dVar9 = param_1->sub_0045EEE0(), 0x28 < (int)dVar9))
    {
      /* ST_CALLSITE[004E9274]: CALL dword ptr [EAX + 0x2c] */
      dVar9 = param_1->sub_0045EEE0();
      if (((int)dVar9 < 0x32) ||
         /* ST_CALLSITE[004E9280]: CALL dword ptr [EDX + 0x2c] */
         (dVar9 = param_1->sub_0045EEE0(), 0x73 < (int)dVar9)) {
        iVar13 = 100;
      }
      else {
        /* ST_CALLSITE[004E9292]: CALL 0x004049b7; direct=004049B7 LookupRecordByte */
        uVar6 = st::fn_004049B7((char)param_1->field_0024);
        /* ST_CALLSITE[004E92A3]: CALL dword ptr [EDX + 0x2c] */
        dVar9 = param_1->sub_0045EEE0();
        iVar13 = *(int *)(&DAT_007e37b0 + ((uint)(byte)uVar6 + dVar9 * 3) * 4);
      }
    }
    else {
      /* ST_CALLSITE[004E9264]: CALL dword ptr [EDX + 0x2c] */
      dVar9 = param_1->sub_0045EEE0();
      iVar13 = *(int *)(&DAT_007e0d9c + dVar9 * 4);
    }
    if (((STField<int>(this,0x4d0) * 100) / 100 < iVar13) || (STField<int>(this,0x42c) == 0))
    {
      bVar2 = false;
    }
    else {
      bVar2 = true;
    }
  }
  if (((STField<int>(this,0x4d8) == 0xffff) && (bVar2)) && (STField<int>(this,0x245) == 0)) {
    if (STField<int>(this,0x5ac) == 0x6c) {
      iVar14 = STField<int>(this,0x61b);
      STField<undefined4>(this,0x4e4) = 0xffffffff;
      STField<undefined4>(this,0x4e8) = 0xffffffff;
      STField<undefined4>(this,0x4ec) = 0xffffffff;
      iVar11 = STField<int>(iVar14,0x5B4);
      iVar13 = iVar11 + 1;
      if (iVar11 <= iVar13) {
        iVar1 = STField<int>(iVar14,0x5B0);
        do {
          if (iVar1 <= iVar1 + 1) {
            sVar12 = STField<short>(iVar14,0x5B8) + 1;
            iVar5 = iVar1;
            do {
              sVar3 = (short)iVar5;
              if (((((sVar3 < 0) || (g_worldGrid.sizeX <= sVar3)) ||
                   (sVar10 = (short)iVar11, sVar10 < 0)) ||
                  ((g_worldGrid.sizeY <= sVar10 || (sVar12 < 0)))) ||
                 ((g_worldGrid.sizeZ <= sVar12 ||
                  (STGridAt3D(g_worldGrid, sVar3, sVar10, sVar12).objects[0] ==
                   nullptr)))) {
                STField<int>(this,0x4e4) = iVar5;
                STField<int>(this,0x4e8) = iVar11;
                STField<int>(this,0x4ec) = STField<int>(iVar14,0x5B8) + 1;
                goto LAB_004e946f;
              }
              iVar5 = iVar5 + 1;
            } while (iVar5 <= iVar1 + 1);
          }
          iVar11 = iVar11 + 1;
        } while (iVar11 <= iVar13);
      }
    }
    else {
      piVar18 = (int *)((int)this + 0x4f0);
      puVar17 = (undefined4 *)((int)this + 0x4ec);
      uVar7 = STField<int>(this,0x1c) * 0x41c64e6d + 0x3039;
      puVar16 = (undefined4 *)((int)this + 0x4e8);
      STField<uint>(this,0x1c) = uVar7;
      puVar15 = (undefined4 *)((int)this + 0x4e4);
      uVar7 = uVar7 >> 0x10;
      iVar13 = STField<int>(this,0x438);
      iVar14 = STField<int>(this,0x434);
      iVar11 = STField<int>(this,0x430);
      /* ST_CALLSITE[004E945C]: CALL dword ptr [EAX + 0x2c] */
      SVar8 = param_1->sub_0045EEE0();

      st::fn_004012B2(STField<uint>(this,0x24),SVar8,iVar11,iVar14,iVar13,puVar15,puVar16,
                         puVar17,uVar7,piVar18);
    }
LAB_004e946f:
    if (((-1 < STField<int>(this,0x4e4)) && (-1 < STField<int>(this,0x4e8))) &&
       (-1 < STField<int>(this,0x4ec))) {
      STField<int>(this,0x4d8) = param_1->field_0018;
      /* ST_CALLSITE[004E949A]: CALL dword ptr [EAX + 0x2c] */
      dVar9 = param_1->sub_0045EEE0();
      STField<dword>(this,0x4dc) = dVar9;
      if (g_tLOFake_00800BCC == nullptr) {

        st::fn_00404395();
      }
      /* ST_CALLSITE[004E94CC]: CALL 0x00401582; direct=00401582 TLOFakeTy::sub_004D0970 */
      st::fn_00401582
                (g_tLOFake_00800BCC,STField<int>(this,0x4e4),STField<int>(this,0x4e8),
                 STField<int>(this,0x4ec));
      STField<undefined4>(this,0x4e0) = 1;
      return 1;
    }
  }
  return 0;
}

// 004E95C0 FUN_004e95c0
#line 4 "decomp/ST.exe/functions/004E95C0/decomp.c"
/* [STPrototypeApplier] Propagated parameter 1.
   Evidence: 00479600 -> 004E95C0 @ 00479D52; STBoatC::Teleport this; stable alias ESI | 00479600 ->
   004E95C0 @ 00479E34; STBoatC::Teleport this; stable alias ESI | 00479600 -> 004E95C0 @ 0047ACBD;
   STBoatC::Teleport this; stable alias ESI | 00479600 -> 004E95C0 @ 0047B0A2; STBoatC::Teleport
   this; stable alias ESI */

undefined4 __thiscall st::fn_004E95C0(void *this,STBoatC *param_1)

{
  uint uVar1;
  uVar1 = 0;
  if (STField<int>(this,0x4d8) == param_1->field_0018) {
    STField<undefined4>(this,0x4d8) = 0xffff;
    if (STField<int>(this,0x4e0) != 0) {
      /* ST_CALLSITE[004E9608]: CALL 0x00401dd4; direct=00401DD4 TLOFakeTy::sub_004D0A80 */
      st::fn_00401DD4
                (g_tLOFake_00800BCC,STField<int>(this,0x4e4),STField<int>(this,0x4e8),
                 STField<int>(this,0x4ec));
      STField<undefined4>(this,0x4e0) = 0;
    }
    uVar1 = 1;
  }
  return uVar1;
}

// 004E9650 FUN_004e9650
#line 4 "decomp/ST.exe/functions/004E9650/decomp.c"
undefined4 __thiscall
st::fn_004E9650(void *this,undefined4 *param_1,undefined4 *param_2,undefined4 *param_3)

{
  *param_3 = 0xffffffff;
  *param_2 = 0xffffffff;
  *param_1 = 0xffffffff;
  if (STField<int>(this,0x4d8) != 0xffff) {
    *param_1 = STField<undefined4>(this,0x4e4);
    *param_2 = STField<undefined4>(this,0x4e8);
    *param_3 = STField<undefined4>(this,0x4ec);
  }
  return 0;
}

// 004E96C0 FUN_004e96c0
#line 4 "decomp/ST.exe/functions/004E96C0/decomp.c"
undefined4 __thiscall st::fn_004E96C0(void *this,int *param_1)

{
  int iVar1_mg0;
  int iVar1;
  int uVar2;
  int local_EAX_378;
  uint uVar3;
  if (STField<int *>(this,0x4d8) != param_1) {
    return 0;
  }
  if (STField<int>(this,0x4e0) == 0) {
    return 0;
  }
  /* ST_CALLSITE[004E9700]: CALL 0x00401dd4; direct=00401DD4 TLOFakeTy::sub_004D0A80 */
  st::fn_00401DD4
            (g_tLOFake_00800BCC,STField<int>(this,0x4e4),STField<int>(this,0x4e8),
             STField<int>(this,0x4ec));
  STField<undefined4>(this,0x4e0) = 0;

  iVar1_mg0 = st::fn_006E62D0
                        (g_playSystem_00802A38,
                         STField<RecoveredRecordView_005EFAE0_855D930D *>(this,0x4d8),
                         reinterpret_cast<int *>(&param_1));
  if (iVar1_mg0 == 0) {
    /* ST_CALLSITE[004E9732]: CALL dword ptr [EAX + 0x2c]; [STIndirectCallsiteApplier] exact slot 0x2C; mode=structural-presentation; signature=__thiscall;/undefined4;pointer:/void */
    iVar1 = STStructuralVirtualCall<undefined4>(param_1, 0x2C);
    /* ST_CALLSITE[004E973F]: CALL dword ptr [EDX + 0x2c]; [STIndirectCallsiteApplier] exact slot 0x2C; mode=structural-presentation; signature=__thiscall;/undefined4;pointer:/void */
    if ((iVar1 < 1) || (iVar1 = STStructuralVirtualCall<undefined4>(param_1, 0x2C), 0x28 < iVar1)) {
      /* ST_CALLSITE[004E975D]: CALL dword ptr [EDX + 0x2c]; [STIndirectCallsiteApplier] exact slot 0x2C; mode=structural-presentation; signature=__thiscall;/undefined4;pointer:/void */
      iVar1 = STStructuralVirtualCall<undefined4>(param_1, 0x2C);
      /* ST_CALLSITE[004E976A]: CALL dword ptr [EAX + 0x2c]; [STIndirectCallsiteApplier] exact slot 0x2C; mode=structural-presentation; signature=__thiscall;/undefined4;pointer:/void */
      if ((iVar1 < 0x32) || (iVar1 = STStructuralVirtualCall<undefined4>(param_1, 0x2C), 0x73 < iVar1)) {
        iVar1 = 100;
      }
      else {
        /* ST_CALLSITE[004E9780]: CALL 0x004049b7; direct=004049B7 LookupRecordByte */
        uVar2 = st::fn_004049B7((char)param_1[9]);
        /* ST_CALLSITE[004E9792]: CALL dword ptr [EAX + 0x2c]; [STIndirectCallsiteApplier] exact slot 0x2C; mode=structural-presentation; signature=__thiscall;/undefined4;pointer:/void */
        iVar1 = STStructuralVirtualCall<undefined4>(param_1, 0x2C);
        iVar1 = *(int *)(&DAT_007e37b0 + ((uint)(byte)uVar2 + iVar1 * 3) * 4);
      }
    }
    else {
      /* ST_CALLSITE[004E974C]: CALL dword ptr [EAX + 0x2c]; [STIndirectCallsiteApplier] exact slot 0x2C; mode=structural-presentation; signature=__thiscall;/undefined4;pointer:/void */
      iVar1 = STStructuralVirtualCall<undefined4>(param_1, 0x2C);
      iVar1 = *(int *)(&DAT_007e0d9c + iVar1 * 4);
    }
    iVar1 = STField<int>(this,0x4d0) + (iVar1 * -100) / 100;
    STField<int>(this,0x4d0) = iVar1;
    if (iVar1 < 0) {
      STField<undefined4>(this,0x4d0) = 0;
    }
  }
  if (STField<int>(this,0x4f0) != 0) {
    if (g_sndUnderAttMeneg_00811798 == nullptr) {
      if (STField<uint>(this,0x24) == (uint)*(byte *)(STField<int>(this,0x10) + 0x112d)) {
        /* ST_CALLSITE[004E983A]: CALL 0x004049b7; direct=004049B7 LookupRecordByte */
        local_EAX_378 = st::fn_004049B7(STField<char>(this,0x23d));
        local_EAX_378 = (int)(byte)local_EAX_378;
        if (local_EAX_378 == 1) {
          iVar1 = *(int *)this;
          uVar3 = 0x218;
        }
        else {
          if (local_EAX_378 == 2) {
            /* ST_CALLSITE[004E9861]: CALL dword ptr [EAX + 0x90] */
            /* ST_PSEUDO[raw_indirect_call]: expected typed vtable or function-table callback call with the machine-proven calling convention */
            (**(code **)(*(int *)this + 0x90))(4,0x2de);
            goto cf_common_exit_004E987A;
          }
          if (local_EAX_378 != 3) goto cf_common_exit_004E987A;
          iVar1 = *(int *)this;
          uVar3 = 0x405;
        }
        /* ST_CALLSITE[004E9874]: CALL dword ptr [EDX + 0x90]; [STIndirectCallsiteApplier] exact slot 0x90; mode=structural-presentation; signature=__thiscall;/void;pointer:/void;/undefined4;/undefined4 */
        /* ST_PSEUDO[raw_indirect_call]: expected typed vtable or function-table callback call with the machine-proven calling convention */
        (**(code **)(iVar1 + 0x90))(4,uVar3);
      }
    }
    else {
      /* ST_CALLSITE[004E9814]: CALL 0x0040321a; direct=0040321A SndUnderAttMenegC::sub_00620670 */
      st::fn_0040321A
                (g_sndUnderAttMeneg_00811798,STField<int>(this,0x5b0),STField<int>(this,0x5b4)
                 ,STField<uint>(this,0x24));
    }
  }
cf_common_exit_004E987A:
  st::fn_004029D7(STField<uint>(this,0x24),STField<int>(this,0x4e4),
                     STField<int>(this,0x4e8),STField<undefined4>(this,0x4ec));
  return 0;
}

// 004E9930 FUN_004e9930
#line 4 "decomp/ST.exe/functions/004E9930/decomp.c"
int __fastcall st::fn_004E9930(RecoveredRecord_004E9930_E29CCD11 *param_1)

{
  int iVar1;

  iVar1 = param_1->field_04F8;
  if ((iVar1 == 0) || (param_1->field_04FC == 0)) {
    iVar1 = 0;
  }
  return iVar1;
}

// 004E9960 FUN_004e9960
#line 4 "decomp/ST.exe/functions/004E9960/decomp.c"
undefined4 __thiscall
st::fn_004E9960(void *this,undefined4 *param_1,undefined4 *param_2,undefined4 *param_3)

{
  if (((STField<int>(this,0x4f8) != 0) && (STField<int>(this,0x4fc) != 0)) &&
     (STField<int>(this,0x61b) != 0)) {
    *param_1 = *(undefined4 *)(STField<int>(this,0x61b) + 0x5b0);
    *param_2 = *(undefined4 *)(STField<int>(this,0x61b) + 0x5b4);
    *param_3 = *(undefined4 *)(STField<int>(this,0x61b) + 0x5b8);
    return 1;
  }
  return 0;
}

// 004E99E0 FUN_004e99e0
#line 4 "decomp/ST.exe/functions/004E99E0/decomp.c"
undefined4 __thiscall
st::fn_004E99E0(void *this,undefined4 param_1,undefined4 param_2,undefined4 param_3)

{
  uint uVar1;
  uint *puVar3;
  uint local_74;
  uint local_70;
  uint local_6c;
  uint local_68;
  uint local_64;
  uint local_60;
  uint local_5c;
  uint local_58;
  uint local_54;
  uint local_50;
  uint local_4c;
  uint local_48;
  uint local_44;
  uint local_40;
  uint local_3c;
  uint local_38;
  uint local_25;
  uint local_21;
  uint local_1d;
  uint local_9;
  if (STField<int>(this,0x4f8) == 0) {
    puVar3 = &local_74;
    memset(puVar3, 0, 0x6f); /* compiler bulk-zero initialization */
    puVar3 = reinterpret_cast<uint *>(((byte *)puVar3 + 0x6c));
    local_70 = STField<undefined4>(this,0x24);
    local_48 = param_1;
    local_3c = (uint)STField<ushort>(this,0x30);
    local_64 = DAT_00791f18;
    local_50 = DAT_00791f18;
    local_21 = 100;
    local_1d = 100;
    local_68 = 1;
    local_6c = 1;
    local_58 = 1;
    local_44 = param_2;
    local_38 = STField<undefined4>(this,0x5c0);
    local_40 = param_3;
    local_25 = STField<undefined4>(this,0x18);
    local_74 = 0x3e9;
    local_9 = 0;
    local_54 = 3;
    local_60 = 1000;
    local_4c = 0x6c;
    local_5c = local_70;
    /* ST_CALLSITE[004E9A9C]: CALL 0x00401bc2; direct=00401BC2 STPlaySystemC::CreateGameObject */
    st::fn_00401BC2
              (g_playSystem_00802A38,0x3e9,0,st::machine_word_boundary_cast<undefined4>((int *)((int)this + 0x61b)),st::machine_word_boundary_cast<undefined4>(&local_74),0);
    uVar1 = *(undefined4 *)(STField<int>(this,0x61b) + 0x18);
    STField<undefined4>(this,0x4fc) = 0;
    STField<undefined4>(this,0x4f8) = uVar1;
    return 0;
  }
  return 0;
}

// 004E9B10 FUN_004e9b10
#line 4 "decomp/ST.exe/functions/004E9B10/decomp.c"
undefined4 __thiscall st::fn_004E9B10(void *this,RecoveredRecord_004E9B10_29E30AA9 *param_1)

{
  int iVar1;

  if (STField<int>(this,0x4f8) != 0) {
    if (STField<int>(this,0x4fc) == 0) {
      iVar1 = param_1->field_0018;
      STField<RecoveredRecord_004E9B10_29E30AA9 *>(this,0x61b) = param_1;
      STField<int>(this,0x4f8) = iVar1;
      STField<undefined4>(this,0x4fc) = 1;
      return 1;
    }
    if (STField<int>(this,0x4f8) != 0) {
      return 0;
    }
  }
  if (param_1->field_0018 != STField<int>(this,0x5d3)) {
    return 0;
  }
  STField<int>(this,0x4f8) = STField<int>(this,0x5d3);
  STField<undefined4>(this,0x4fc) = 1;
  STField<RecoveredRecord_004E9B10_29E30AA9 *>(this,0x61b) = param_1;
  return 1;
}

// 004E9BB0 FUN_004e9bb0
#line 4 "decomp/ST.exe/functions/004E9BB0/decomp.c"
undefined4 __thiscall st::fn_004E9BB0(void *this,RecoveredRecord_004E9BB0_CD9D470B *param_1)

{
  if ((STField<int>(this,0x4f8) == param_1->field_0018) && (STField<int>(this,0x4fc) != 0)) {
    STField<undefined4>(this,0x4f8) = 0;
    STField<undefined4>(this,0x4fc) = 0;
    STField<undefined4>(this,0x61b) = 0;
  }
  return 0;
}

// 004E9C00 FUN_004e9c00
#line 4 "decomp/ST.exe/functions/004E9C00/decomp.c"
void __fastcall st::fn_004E9C00(RecoveredRecord_004E9C00_4C56ED05 *param_1)

{
  param_1->field_046C = 0;
  param_1->field_0470 = 0;
  return;
}

// 004E9C20 FUN_004e9c20
#line 4 "decomp/ST.exe/functions/004E9C20/decomp.c"
undefined4 __fastcall st::fn_004E9C20(RecoveredRecordView_004E9C20_2DA6BDD3 *param_1)

{
  int iVar1;
  RecoveredRecordView_004E9C20_2DA6BDD3 *local_8;

  if (param_1->field_046C != 0) {
    local_8 = param_1;
    if (param_1->field_048C != 0) {

      iVar1 = st::fn_006E62D0
                        (g_playSystem_00802A38,
                         (RecoveredRecordView_005EFAE0_855D930D *)param_1->field_0470,
                         reinterpret_cast<int *>(&local_8));
      if (iVar1 == 0) {

        st::fn_00404971(local_8,reinterpret_cast<STBoatC *>(param_1));
        param_1->field_048C = 0;
      }
    }
    if (param_1->field_0494 != 0) {
      /* ST_CALLSITE[004E9C8D]: CALL 0x00401dd4; direct=00401DD4 TLOFakeTy::sub_004D0A80 */
      st::fn_00401DD4
                (g_tLOFake_00800BCC,param_1->field_0480,param_1->field_0484,param_1->field_0488);
      param_1->field_0494 = 0;
    }
  }
  return 0;
}

// 004EA460 FUN_004ea460
#line 4 "decomp/ST.exe/functions/004EA460/decomp.c"
undefined4 __thiscall
st::fn_004EA460(void *this,int param_1,RecoveredRecordView_004EA460_01FB090B *param_2)

{
  uint uVar1;
  uint uVar2;
  int iVar3;
  int iVar3_mg0;

  if (((STField<int>(this,0x245) == 4) && (STField<int>(this,0x46c) == 0)) &&
     ((param_2 != nullptr ||

      (iVar3_mg0 = st::fn_006E62D0
                             (g_playSystem_00802A38,(RecoveredRecordView_005EFAE0_855D930D *)param_1
                              ,reinterpret_cast<int *>(&param_2)), iVar3_mg0 == 0)))) {
    STField<undefined4>(this,0x46c) = 1;
    STField<int>(this,0x470) = param_1;
    STField<undefined4>(this,0x48c) = 0;
    STField<undefined4>(this,0x494) = 0;
    uVar1 = param_2->field_05B0;
    STField<undefined4>(this,0x474) = uVar1;
    uVar2 = param_2->field_05B4;
    STField<undefined4>(this,0x478) = uVar2;
    iVar3 = param_2->field_05B8;
    STField<int>(this,0x47c) = iVar3;
    /* ST_CALLSITE[004EA4F0]: CALL 0x0040542a; direct=0040542A TLOBaseTy::sub_004C6C70 */
    st::fn_0040542A(static_cast<TLOBaseTy *>(this),uVar1,uVar2,iVar3 + 1);
  }
  return 0;
}

// 004EA530 FUN_004ea530
#line 4 "decomp/ST.exe/functions/004EA530/decomp.c"
undefined4 __thiscall st::fn_004EA530(void *this,short param_1,short param_2,short param_3)

{
  RecoveredRecordView_004EA460_01FB090B *this_00;
  int iVar1;

  if (((((-1 < param_1) && (param_1 < g_worldGrid.sizeX)) && (-1 < param_2)) &&
      ((param_2 < g_worldGrid.sizeY && (-1 < param_3)))) &&
     ((param_3 < g_worldGrid.sizeZ &&
      (this_00 = reinterpret_cast<RecoveredRecordView_004EA460_01FB090B *>(STGridAt3D(g_worldGrid, param_1, param_2, param_3).objects[0]),
      this_00 != nullptr)))) {
    /* ST_CALLSITE[004EA5A9]: CALL dword ptr [EDX + 0x2c]; [STIndirectCallsiteApplier] exact slot 0x2C; mode=structural-presentation; signature=__thiscall;/undefined4;pointer:/void */
    iVar1 = STStructuralVirtualCall<undefined4>(this_00, 0x2C);
    /* ST_CALLSITE[004EA5B5]: CALL dword ptr [EAX + 0x2c]; [STIndirectCallsiteApplier] exact slot 0x2C; mode=structural-presentation; signature=__thiscall;/undefined4;pointer:/void */
    if ((iVar1 != 0x37) && (iVar1 = STStructuralVirtualCall<undefined4>(this_00, 0x2C), iVar1 != 0x6c)) {
      return 0;
    }

    iVar1 = st::fn_00401EAB(this_00,STField<uint>(this,0x24));
    if (iVar1 != 0) {

      st::fn_004058E4(this,*(int *)&this_00->field_0x18,this_00);
    }
  }
  return 0;
}

// 004EA6C0 FUN_004ea6c0
#line 4 "decomp/ST.exe/functions/004EA6C0/decomp.c"
/* [STPrototypeApplier] Propagated return.
   Evidence: 004EA6C0 returns zeroed full register at 004EA6C5 @ 004EA6C7 */

uint __fastcall st::fn_004EA6C0(int param_1)

{
  /* ST_CALLSITE[004EA6C0]: CALL 0x00404e9e; direct=00404E9E TLOBaseTy::sub_004EA620 */
  st::fn_00404E9E(st::storage_bit_cast<TLOBaseTy *>(param_1));
  return 0;
}

// 004EA6E0 FUN_004ea6e0
#line 4 "decomp/ST.exe/functions/004EA6E0/decomp.c"
/* [STReturnSemanticsApplier] ignored_eax_void.
   Evidence: all observed direct callers ignore the return register (ignored=2, used=0, unknown=0),
   and decompilation contains no value return */

void __stdcall st::fn_004EA6E0(uint param_1,int param_2,int param_3,undefined4 param_4)

{
  int uVar1;
  int iVar1;

  /* ST_CALLSITE[004EA6EC]: CALL 0x004049b7; direct=004049B7 LookupRecordByte */
  uVar1 = st::fn_004049B7(DAT_0080874d);
  uVar1 = (int)(byte)uVar1;
  if (uVar1 == 1) {
    iVar1 = st::fn_0040186B((uint)DAT_0080874d,0x40);
  }
  else if (uVar1 == 2) {
    iVar1 = st::fn_0040186B((uint)DAT_0080874d,0x8f);
  }
  else {
    if (uVar1 != 3) {
      return;
    }
    iVar1 = st::fn_0040186B((uint)DAT_0080874d,0x4d);
  }
  if ((iVar1 != 0) && (g_sndUnderAttMeneg_00811798 != nullptr)) {
    /* ST_CALLSITE[004EA765]: CALL 0x00403e2c; direct=00403E2C SndUnderAttMenegC::sub_006202B0 */
    st::fn_00403E2C(g_sndUnderAttMeneg_00811798,param_2,param_3,param_4,param_1);
  }
  return;
}

// 004EA7A0 FUN_004ea7a0
#line 4 "decomp/ST.exe/functions/004EA7A0/decomp.c"
undefined4 __fastcall st::fn_004EA7A0(RecoveredRecordView_004EA7A0_FED0CB95 *param_1)

{
  param_1->field_04D0 = 0;
  param_1->field_0261 = 0;
  param_1->field_04EC = g_playSystem_00802A38->field_00E4;
  return 0;
}

// 004EA7E0 FUN_004ea7e0
#line 4 "decomp/ST.exe/functions/004EA7E0/decomp.c"
undefined4 __fastcall st::fn_004EA7E0(RecoveredRecordView_004D9BD0_719E5213 *param_1)

{
  int iVar1;

  iVar1 = param_1->field_0245;
  if (iVar1 == 0) {
    if (param_1->field_04D0 != 0) {
      if (param_1->field_04D0 != 1) {
        return 0;
      }
      param_1->field_0261 = 1;
      return 0;
    }
  }
  else {
    if ((iVar1 != 1) && (iVar1 != 6)) {
      return 0;
    }
    param_1->field_04D0 = 0;
  }
  param_1->field_0261 = 0;
  return 0;
}

// 004EA830 FUN_004ea830
#line 4 "decomp/ST.exe/functions/004EA830/decomp.c"
/* [STPrototypeApplier] Propagated return.
   Evidence: 004EA830 returns literal 1 at 004EA84E @ 004EA853 */

uint __fastcall st::fn_004EA830(TLOBaseTy *param_1)

{
  if ((param_1->field_04D0 == CASE_0) || (param_1->field_04D0 == CASE_2)) {
    param_1->field_04D0 = CASE_1;
    /* ST_CALLSITE[004EA849]: CALL 0x00401a0f; direct=00401A0F TLOBaseTy::AddSprInit */
    st::fn_00401A0F(param_1);
  }
  return 1;
}

// 004EA870 FUN_004ea870
#line 4 "decomp/ST.exe/functions/004EA870/decomp.c"
undefined4 __fastcall st::fn_004EA870(TLOBaseTy *param_1)

{
  int iVar1;
  dword dVar2;
  DArrayOf_STGameObjCPtr *array;
  uint index;
  TLOBaseTy *local_8;

  if ((param_1->field_04D0 == CASE_0) &&
     (st::machine_word_boundary_cast<uint>(param_1->field_04E0[3] + 0x19) <= g_playSystem_00802A38->field_00E4)) {
    param_1->field_04E0[3] = g_playSystem_00802A38->field_00E4;
    local_8 = param_1;
    /* ST_CALLSITE[004EA8B4]: CALL 0x00405ace; direct=00405ACE TLOBaseTy::sub_004C7860 */
    iVar1 = st::fn_00405ACE(param_1,3,0,1,1,1);
    if ((iVar1 != 0) &&

       ((iVar1 = st::fn_0040283D(param_1), iVar1 != 0 &&
        (g_packedRecords_A62x8[(int)param_1->field_0024].field1600_0x7d6 != 0)))) {
      array = g_packedRecords_A62x8[(int)param_1->field_0024].field3_0x9;
      index = 0;
      if (array->count != 0) {

        while (((st::fn_006ACC70(reinterpret_cast<DArrayTy *>(array),index,&local_8), local_8 == nullptr ||
                /* ST_CALLSITE[004EA91E]: CALL dword ptr [EAX + 0x2c] */
                (dVar2 = local_8->vfunc_2C(), dVar2 != 0x44)) ||
               (local_8->field_04D0 == CASE_0))) {
          index = index + 1;
          array = g_packedRecords_A62x8[(int)param_1->field_0024].field3_0x9;
          if (array->count <= index) {
            return 0;
          }
        }
        /* ST_CALLSITE[004EA965]: CALL 0x00405ace; direct=00405ACE TLOBaseTy::sub_004C7860 */
        iVar1 = st::fn_00405ACE(param_1,3,0,1,1,1);

        if ((iVar1 != 0) && (iVar1 = st::fn_0040283D(param_1), iVar1 != 0)) {

          st::fn_00405759(param_1,3,0,1,0,0xffffffff,0,0xff,nullptr);
          param_1->field_04D0 = CASE_2;
          /* ST_CALLSITE[004EA9A7]: CALL 0x00402cf7; direct=00402CF7 TLOBaseTy::RotateSpr */
          st::fn_00402CF7(param_1,0);
        }
        st::fn_00404A48(reinterpret_cast<RecoveredRecordView_004DEA40_A555DAF1 *>(local_8));
        return 0;
      }
    }
  }
  return 0;
}

// 004EAD90 FUN_004ead90
#line 4 "decomp/ST.exe/functions/004EAD90/decomp.c"
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4 __fastcall st::fn_004EAD90(RecoveredRecordView_004EAD90_F1F407DB *param_1)

{
  int iVar1;
  int iVar2;
  int iVar3;
  int iVar4;
  int iVar5;
  int iVar6;

  iVar1 = param_1->field_04D0;
  if (((1 < *(int *)(&DAT_0079aa08 + iVar1 * 4)) &&
      (param_1->field_04D4 < *(int *)(&DAT_0079aa08 + iVar1 * 4))) &&
     ((uint)(param_1->field_04DC + param_1->field_04D8) <= g_playSystem_00802A38->field_00E4)) {
    param_1->field_04D8 = g_playSystem_00802A38->field_00E4;
    iVar6 = param_1->field_04D4 + 1;
    iVar5 = iVar1 * 0x18;
    param_1->field_04D4 = iVar6;
    iVar1 = *(int *)(&DAT_0079aa08 + iVar1 * 4);
    iVar2 = *(int *)(&DAT_0079aa20 + iVar5);
    iVar3 = *(int *)(&DAT_0079aa2c + iVar5);
    iVar4 = ((*(int *)(&DAT_0079aa28 + iVar5) - *(int *)(&DAT_0079aa1c + iVar5)) * iVar6) / iVar1 +
            *(int *)(&DAT_0079aa1c + iVar5) + (int)param_1->field_0043;
    param_1->field_04E0 =
         (int)param_1->field_0041 +
         *(int *)(&DAT_0079aa18 + iVar5) +
         ((*(int *)(&DAT_0079aa24 + iVar5) - *(int *)(&DAT_0079aa18 + iVar5)) * iVar6) / iVar1;
    param_1->field_04E4 = iVar4;
    iVar1 = (int)param_1->field_0045 + ((iVar3 - iVar2) * iVar6) / iVar1 + iVar2;
    param_1->field_04E8 = iVar1;
    /* ST_CALLSITE[004EAECC]: CALL 0x004045d9; direct=004045D9 STT3DSprC::sub_004AD3C0 */
    st::fn_004045D9
              (static_cast<STT3DSprC *>(param_1->field_05FF),(float)param_1->field_04E0 * _DAT_007904f8 * _DAT_007904f0,
               (float)iVar4 * _DAT_007904f8 * _DAT_007904f0,
               (float)iVar1 * _DAT_007904f8 * _DAT_007904f0 + _DAT_007904fc);
    if ((*(int *)(&DAT_0079aa08 + param_1->field_04D0 * 4) <= param_1->field_04D4) &&
       (param_1->field_04D0 == 3)) {
      /* ST_CALLSITE[004EAEEF]: CALL 0x00403efe; direct=00403EFE TLOBaseTy::sub_004C4550 */
      st::fn_00403EFE(reinterpret_cast<TLOBaseTy *>(param_1),nullptr);
    }
  }
  return 0;
}

// 004EAF60 FUN_004eaf60
#line 4 "decomp/ST.exe/functions/004EAF60/decomp.c"
undefined4 __fastcall st::fn_004EAF60(RecoveredRecord_004EAF60_69129DB1 *param_1)

{
  int iVar1;
  uint uVar2;
  iVar1 = param_1->field_04D0;
  uVar2 = 0;
  if ((-1 < iVar1) && ((iVar1 < 3 || (iVar1 == 3)))) {
    uVar2 = 1;
  }
  return uVar2;
}

// 004EAF90 FUN_004eaf90
#line 4 "decomp/ST.exe/functions/004EAF90/decomp.c"
undefined4 __fastcall st::fn_004EAF90(RecoveredRecordView_004EAF90_6FAC7F27 *param_1)

{
  uint uVar1;
  uVar1 = 0;
  switch(param_1->field_04D0) {
  case 1:
    if (param_1->field_04D4 == DAT_0079aa0c + -1) {
      return 1;
    }
    break;
  case 3:
    if (param_1->field_04D4 < DAT_0079aa14) {
      return 0;
    }
  case 0:
  case 2:
    uVar1 = 1;
  }
  return uVar1;
}

// 004EB150 FUN_004eb150
#line 4 "decomp/ST.exe/functions/004EB150/decomp.c"
undefined4 __thiscall st::fn_004EB150(void *this,int param_1)

{
  int iVar1;
  int iVar2;
  int iVar3;
  byte bVar4;
  uint uVar5;
  int *piVar6;
  int *piVar7;
  int iVar8;

  iVar3 = param_1;
  uVar5 = STField<int>(this,0x1c) * 0x41c64e6d + 0x3039;
  STField<uint>(this,0x1c) = uVar5;
  if ((uVar5 >> 0x10) % 0x385 + 0x834 + g_packedRecords_A62x8[param_1].field1963_0x9c2 <=
      g_playSystem_00802A38->field_00E4) {
    g_packedRecords_A62x8[param_1].field1963_0x9c2 = g_playSystem_00802A38->field_00E4;
    /* ST_CALLSITE[004EB1B0]: CALL 0x004049b7; direct=004049B7 LookupRecordByte */
    bVar4 = st::fn_004049B7((char)param_1);
    if (bVar4 != 3) {
      if ((g_playSystem_00802A38->field_00E4 < 30000) ||
         (0 < (int)g_packedRecords_A62x8[param_1].field1964_0x9c6)) {
        if ((59999 < g_playSystem_00802A38->field_00E4) &&
           ((int)g_packedRecords_A62x8[param_1].field1964_0x9c6 < 2)) {
          g_packedRecords_A62x8[param_1].field1964_0x9c6 = 2;
        }
        /* ST_PSEUDO[stack_slot_reuse]: compiler reused a dead incoming argument slot; split the post-write lifetime into a local variable */
        param_1 = 0;
        iVar8 = 0;
        piVar6 = reinterpret_cast<int *>(&g_packedRecords_A62x8[iVar3].field1952_0x9a2);
      }
      else {
        g_packedRecords_A62x8[param_1].field1964_0x9c6 = 1;
        param_1 = 0;
        iVar8 = 0;
        piVar6 = reinterpret_cast<int *>(&g_packedRecords_A62x8[iVar3].field1952_0x9a2);
      }
      while( true ) {
        do {
          piVar6[1] = *piVar6;
          piVar7 = piVar6 + 2;
          iVar1 = iVar8 + (param_1 + g_packedRecords_A62x8[iVar3].field1964_0x9c6 * 2) * 2;
          iVar2 = (&DAT_007c15c4)[iVar1 * 2];
          iVar1 = *(int *)(&DAT_007c15c0 + iVar1 * 8);
          uVar5 = STField<int>(this,0x1c) * 0x41c64e6d + 0x3039;
          STField<uint>(this,0x1c) = uVar5;
          iVar8 = iVar8 + 1;
          *piVar6 = (uVar5 >> 0x10) % ((iVar2 - iVar1) + 1U) + iVar1;
          piVar6 = piVar7;
        } while (iVar8 < 2);
        param_1 = param_1 + 1;
        if (1 < param_1) break;
        iVar8 = 0;
      }
    }
  }
  return 0;
}

// 004EB300 FUN_004eb300
#line 4 "decomp/ST.exe/functions/004EB300/decomp.c"
/* [STAbiConsistencyApplier] ecx_context_register target=function:-1: prototype=undefined4 __stdcall
   FUN_004eb300(STAllPlayersC * context, uint param_2, int param_3, int param_4, int param_5)
   previous_return_type=/undefined4 Evidence: incoming ECX reaches only unadjusted __thiscall
   receivers of /STAllPlayersC; receiver_calls=1; exact RET purge=16 matches declared stack
   bytes=16; sites=004EB551 -> STAllPlayersC::sub_004D8B70 receiver=/STAllPlayersC */

undefined4 __stdcall st::fn_004EB300(STAllPlayersC *context,uint param_2,int param_3,int param_4,int param_5)

{
  byte bVar1;
  int iVar2;
  int iVar3;
  char recordIndex;

  recordIndex = (char)param_2;
  /* ST_CALLSITE[004EB30C]: CALL 0x004049b7; direct=004049B7 LookupRecordByte */
  bVar1 = st::fn_004049B7(recordIndex);
  if (bVar1 == 3) {
    /* ST_PSEUDO[stack_slot_reuse]: compiler reused a dead incoming argument slot; split the post-write lifetime into a local variable */
    if (param_3 == 0xdd) {
      iVar3 = g_packedRecords_A62x8[param_2].field1954_0x9aa;

      iVar2 = st::fn_00403954(recordIndex);
      if (iVar2 < param_5) goto cf_common_exit_004EB53A;

      st::fn_00403418(recordIndex,param_5);
      param_5 = iVar3 * param_5;
    }
    else if (param_3 == 0xe2) {
      iVar3 = g_packedRecords_A62x8[param_2].field1958_0x9ba;

      iVar2 = st::fn_00402284(recordIndex);
      if (iVar2 < param_5) goto cf_common_exit_004EB53A;

      st::fn_00403814(param_2,param_5);
      param_5 = param_5 / iVar3;
    }
    else {

      if ((param_3 != 0xe3) || (iVar3 = st::fn_004036A7(param_2), iVar3 < param_5))
      goto cf_common_exit_004EB53A;

      st::fn_004043F9(param_2,param_5);
    }
    if (param_5 == 0) goto cf_common_exit_004EB53A;
    if (param_4 != 0xdd) {
      if (param_4 == 0xe2) {

        st::fn_00405E6B(param_2,g_packedRecords_A62x8[param_2].field1956_0x9b2 * param_5);
      }
      else if (param_4 == 0xe3) {

        st::fn_00403332(param_2,param_5);
      }
      goto cf_common_exit_004EB53A;
    }
    iVar3 = param_5 / (int)g_packedRecords_A62x8[param_2].field1952_0x9a2;
  }
  else {
    if (param_3 == 0xdc) {

      iVar3 = st::fn_004016E0(recordIndex);
      if (iVar3 < param_5) goto cf_common_exit_004EB53A;

      st::fn_00403166(recordIndex,param_5);
    }
    else if (param_3 == 0xdd) {
      iVar3 = g_packedRecords_A62x8[param_2].field1954_0x9aa;

      iVar2 = st::fn_00403954(recordIndex);
      if (iVar2 < param_5) goto cf_common_exit_004EB53A;

      st::fn_00403418(recordIndex,param_5);
      param_5 = param_5 / iVar3;
    }
    else {
      if (param_3 != 0xde) goto cf_common_exit_004EB53A;
      iVar3 = g_packedRecords_A62x8[param_2].field1958_0x9ba;

      iVar2 = st::fn_00402284(recordIndex);
      if (iVar2 < param_5) goto cf_common_exit_004EB53A;

      st::fn_00405367(recordIndex,param_5);
      param_5 = param_5 / iVar3;
    }
    if (param_5 == 0) goto cf_common_exit_004EB53A;
    if (param_4 == 0xdc) {

      st::fn_00404336(recordIndex,param_5);
      goto cf_common_exit_004EB53A;
    }
    if (param_4 != 0xdd) {
      if (param_4 == 0xde) {

        st::fn_004055E7(recordIndex,g_packedRecords_A62x8[param_2].field1956_0x9b2 * param_5);
      }
      goto cf_common_exit_004EB53A;
    }
    iVar3 = g_packedRecords_A62x8[param_2].field1952_0x9a2 * param_5;
  }

  st::fn_00404412(recordIndex,iVar3);
cf_common_exit_004EB53A:

  st::fn_004028F6(recordIndex);
  if (param_2 == DAT_0080874d) {
    /* ST_CALLSITE[004EB551]: CALL 0x00404b8d; direct=00404B8D STAllPlayersC::sub_004D8B70 */
    st::fn_00404B8D(context,recordIndex);
  }
  return 0;
}

// 004EB6D0 FUN_004eb6d0
#line 4 "decomp/ST.exe/functions/004EB6D0/decomp.c"
undefined4 __thiscall st::fn_004EB6D0(void *this,int param_1,int param_2,int param_3,int param_4)

{
  byte bVar1;
  int iVar2;
  int uVar2;

  if (param_4 == 0) {
    return 0;
  }
  /* ST_CALLSITE[004EB6ED]: CALL 0x004049b7; direct=004049B7 LookupRecordByte */
  bVar1 = st::fn_004049B7(STField<char>(this,0x24));
  if (bVar1 == 3) {
    if (param_2 == 0xdd) {
      if (param_1 == 2) {

        iVar2 = st::fn_004036A7(STField<int>(this,0x24));
        if (iVar2 < param_3 * param_4) {
          return 0;
        }

        st::fn_00404412(STField<char>(this,0x24),param_3);

        st::fn_004043F9(STField<int>(this,0x24),param_3 * param_4);
      }
      else {
        if (param_1 != 3) {
          return 0;
        }

        iVar2 = st::fn_00403954(STField<char>(this,0x24));
        if (iVar2 < param_3) {
          return 0;
        }

        st::fn_00403418(STField<char>(this,0x24),param_3);

        st::fn_00403332(STField<int>(this,0x24),param_3 * param_4);
      }
    }
    else {
      if (param_2 != 0xde) {
        return 0;
      }
      if (param_1 == 2) {

        iVar2 = st::fn_004036A7(STField<int>(this,0x24));
        if (iVar2 < param_3 / param_4) {
          return 0;
        }

        st::fn_00405E6B(STField<int>(this,0x24),param_3);

        st::fn_004043F9(STField<int>(this,0x24),param_3 / param_4);
      }
      else {
        if (param_1 != 3) {
          return 0;
        }

        iVar2 = st::fn_00401E6A(STField<byte *>(this,0x24));
        if (iVar2 < param_3) {
          return 0;
        }

        st::fn_00403814(STField<int>(this,0x24),param_3);

        st::fn_00403332(STField<int>(this,0x24),param_3 / param_4);
      }
    }
    goto cf_common_exit_004EB94E;
  }
  if (param_2 == 0xdd) {
    if (param_1 == 2) {

      iVar2 = st::fn_004016E0(STField<char>(this,0x24));
      if (iVar2 < param_3 / param_4) {
        return 0;
      }

      st::fn_00404412(STField<char>(this,0x24),param_3);
      goto LAB_004eb93e;
    }
    if (param_1 != 3) {
      return 0;
    }

    iVar2 = st::fn_00403954(STField<char>(this,0x24));
    if (iVar2 < param_3) {
      return 0;
    }

    st::fn_00403418(STField<char>(this,0x24),param_3);
  }
  else {
    if (param_2 != 0xde) {
      return 0;
    }
    if (param_1 == 2) {

      iVar2 = st::fn_004016E0(STField<char>(this,0x24));
      if (iVar2 < param_3 / param_4) {
        return 0;
      }

      st::fn_004055E7(STField<char>(this,0x24),param_3);
LAB_004eb93e:

      st::fn_00403166(STField<char>(this,0x24),param_3 / param_4);
      goto cf_common_exit_004EB94E;
    }
    if (param_1 != 3) {
      return 0;
    }

    iVar2 = st::fn_00402284(STField<char>(this,0x24));
    if (iVar2 < param_3) {
      return 0;
    }

    st::fn_00405367(STField<char>(this,0x24),param_3);
  }

  st::fn_00404336(STField<char>(this,0x24),param_3 / param_4);
cf_common_exit_004EB94E:

  st::fn_004028F6(STField<char>(this,0x24));
  if (STField<uint>(this,0x24) == (uint)*(byte *)(STField<int>(this,0x10) + 0x112d)) {
    /* ST_CALLSITE[004EB978]: CALL 0x00404b8d; direct=00404B8D STAllPlayersC::sub_004D8B70 */
    st::fn_00404B8D(g_allPlayers_007FA174,(char)STField<uint>(this,0x24));
    /* ST_CALLSITE[004EB987]: CALL 0x004049b7; direct=004049B7 LookupRecordByte */
    uVar2 = st::fn_004049B7(STField<char>(this,0x24));
    uVar2 = (int)(byte)uVar2;
    if (uVar2 == 1) {
      /* ST_CALLSITE[004EB9D0]: CALL dword ptr [EDX + 0x90]; [STIndirectCallsiteApplier] exact slot 0x90; mode=structural-presentation; signature=__thiscall;/undefined4;pointer:/void;/undefined4;/undefined4 */
      STStructuralVirtualCall<undefined4>(this, 0x90, 6, 0x6e);
    }
    else {
      if (uVar2 == 2) {
        /* ST_CALLSITE[004EB9B9]: CALL dword ptr [EAX + 0x90]; [STIndirectCallsiteApplier] exact slot 0x90; mode=structural-presentation; signature=__thiscall;/undefined4;pointer:/void;/undefined4;/undefined4 */
        STStructuralVirtualCall<undefined4>(this, 0x90, 6, 0x6f);
        return 0;
      }
      if (uVar2 == 3) {
        /* ST_CALLSITE[004EB9A2]: CALL dword ptr [EDX + 0x90]; [STIndirectCallsiteApplier] exact slot 0x90; mode=structural-presentation; signature=__thiscall;/undefined4;pointer:/void;/undefined4;/undefined4 */
        STStructuralVirtualCall<undefined4>(this, 0x90, 6, 0x70);
        return 0;
      }
    }
  }
  return 0;
}

// 004EBAB0 FUN_004ebab0
#line 4 "decomp/ST.exe/functions/004EBAB0/decomp.c"
undefined4 __thiscall st::fn_004EBAB0(void *this,int param_1,int param_2)

{
  byte bVar1;
  int iVar2;


  iVar2 = st::fn_00405470(static_cast<STBoatC *>(this));
  if ((iVar2 != 0) && (STField<int>(this,0x5b8) < g_worldGrid.sizeZ + -1)) {
    if (param_1 == 0xdc) {

      iVar2 = st::fn_004016E0(STField<char>(this,0x24));
      if (iVar2 < param_2) {
        return 0;
      }

      st::fn_00403166(STField<char>(this,0x24),param_2);
    }
    else if (param_1 == 0xdd) {

      iVar2 = st::fn_00403954(STField<char>(this,0x24));
      if (iVar2 < param_2) {
        return 0;
      }

      st::fn_00403418(STField<char>(this,0x24),param_2);
    }
    else {
      if (param_1 != 0xde) {
        return 0;
      }
      /* ST_CALLSITE[004EBAFF]: CALL 0x004049b7; direct=004049B7 LookupRecordByte */
      bVar1 = st::fn_004049B7(STField<char>(this,0x24));
      if (bVar1 == 3) {

        iVar2 = st::fn_00401E6A(STField<byte *>(this,0x24));
        if (iVar2 < param_2) {
          return 0;
        }

        st::fn_00403814(STField<int>(this,0x24),param_2);
      }
      else {

        iVar2 = st::fn_00402284(STField<char>(this,0x24));
        if (iVar2 < param_2) {
          return 0;
        }

        st::fn_00405367(STField<char>(this,0x24),param_2);
      }
    }

    st::fn_004028F6(STField<char>(this,0x24));
    if (STField<uint>(this,0x24) == (uint)*(byte *)(STField<int>(this,0x10) + 0x112d)) {
      /* ST_CALLSITE[004EBBE1]: CALL 0x00404b8d; direct=00404B8D STAllPlayersC::sub_004D8B70 */
      st::fn_00404B8D(g_allPlayers_007FA174,(char)STField<uint>(this,0x24));
    }
    STField<undefined4>(this,0x4d0) = 2;
    STField<int>(this,0x4dc) = param_1;
    STField<int>(this,0x4e0) = param_2;
    STField<undefined4>(this,0x4ec) = 0;
    /* ST_CALLSITE[004EBC10]: CALL 0x004049b7; direct=004049B7 LookupRecordByte */
    bVar1 = st::fn_004049B7(STField<char>(this,0x24));
    STField<uint>(this,0x50c) = (uint)bVar1;
    /* ST_CALLSITE[004EBC24]: CALL 0x00402cf7; direct=00402CF7 TLOBaseTy::RotateSpr */
    st::fn_00402CF7(static_cast<TLOBaseTy *>(this),0);
  }
  return 0;
}

// 004EBCB0 FUN_004ebcb0
#line 4 "decomp/ST.exe/functions/004EBCB0/decomp.c"
void __thiscall st::fn_004EBCB0(void *this,int param_1,int param_2)

{
  byte bVar1;
  int iVar2;


  iVar2 = st::fn_00405470(static_cast<STBoatC *>(this));
  if ((iVar2 != 0) && (STField<int>(this,0x5b8) < g_worldGrid.sizeZ + -1)) {
    STField<int>(this,0x508) = param_1;
    STField<undefined4>(this,0x4d0) = 3;
    STField<int>(this,0x50c) = param_2;
    STField<undefined4>(this,0x4dc) = 0;
    STField<undefined4>(this,0x4e0) = 0;
    STField<undefined4>(this,0x4ec) = 0;
    /* ST_CALLSITE[004EBD0C]: CALL 0x00402cf7; direct=00402CF7 TLOBaseTy::RotateSpr */
    st::fn_00402CF7(static_cast<TLOBaseTy *>(this),0);
    if (STField<int>(this,0x5ac) == 0x52) {
      iVar2 = *(int *)this;
      /* ST_CALLSITE[004EBD2C]: CALL 0x004049b7; direct=004049B7 LookupRecordByte */
      bVar1 = st::fn_004049B7(STField<char>(this,0x23d));
      /* ST_CALLSITE[004EBD43]: CALL dword ptr [EDI + 0x90]; [STIndirectCallsiteApplier] exact slot 0x90; mode=structural-presentation; signature=__thiscall;/undefined4;pointer:/void;/undefined4;/undefined4 */
      /* ST_PSEUDO[raw_indirect_call]: expected typed vtable or function-table callback call with the machine-proven calling convention */
      (**(code **)(iVar2 + 0x90))(3,(-(uint)(bVar1 != 2) & 0xffffff3b) + 0x35e);
      return;
    }
    if (STField<int>(this,0x5ac) == 0x5f) {
      /* ST_CALLSITE[004EBD5F]: CALL dword ptr [EDX + 0x90]; [STIndirectCallsiteApplier] exact slot 0x90; mode=structural-presentation; signature=__thiscall;/undefined4;pointer:/void;/undefined4;/undefined4 */
      STStructuralVirtualCall<undefined4>(this, 0x90, 3, 0x3b1);
    }
  }
  return;
}

// 004EBDA0 FUN_004ebda0
#line 4 "decomp/ST.exe/functions/004EBDA0/decomp.c"
void __thiscall
st::fn_004EBDA0(void *this,int param_1,int param_2,int param_3,undefined4 param_4,undefined4 param_5,
            undefined4 param_6)

{
  int iVar1;

  if ((STField<int>(this,0x508) == param_1) && (STField<int>(this,0x4d0) == 3)) {

    iVar1 = st::fn_004042AF((void *)((int)this + 0x1d5),'\x0e');
    if (iVar1 == *(int *)(STField<int>(this,0x1f5) + 0x20c)) {
      if (param_2 == 0xdc) {

        st::fn_00404336(STField<char>(this,0x24),param_3);
      }
      else if (param_2 == 0xdd) {

        st::fn_00404412(STField<char>(this,0x24),param_3);
      }
      else if (param_2 == 0xde) {

        st::fn_004055E7(STField<char>(this,0x24),param_3);
      }

      st::fn_004028F6(STField<char>(this,0x24));
      if (STField<uint>(this,0x24) == (uint)*(byte *)(STField<int>(this,0x10) + 0x112d)) {
        /* ST_CALLSITE[004EBE5A]: CALL 0x00404b8d; direct=00404B8D STAllPlayersC::sub_004D8B70 */
        st::fn_00404B8D(g_allPlayers_007FA174,(char)STField<uint>(this,0x24));
      }
      STField<undefined4>(this,0x4fc) = param_4;
      STField<undefined4>(this,0x500) = param_5;
      STField<undefined4>(this,0x504) = param_6;
      STField<undefined4>(this,0x4d0) = 6;
      STField<undefined4>(this,0x510) = 0;
      STField<uint>(this,0x514) = g_playSystem_00802A38->field_00E4;

      st::fn_00401F0F(static_cast<RecoveredRecordView_004EC0F0_2BA6D5E3 *>(this));
      /* ST_CALLSITE[004EBEAA]: CALL 0x00402cf7; direct=00402CF7 TLOBaseTy::RotateSpr */
      st::fn_00402CF7(static_cast<TLOBaseTy *>(this),0);
    }
  }
  return;
}

// 004EBF10 FUN_004ebf10
#line 4 "decomp/ST.exe/functions/004EBF10/decomp.c"
void __thiscall st::fn_004EBF10(void *this,int param_1)

{
  int iVar1;
  byte bVar2;

  if (STField<int>(this,0x508) == param_1) {
    STField<undefined4>(this,0x4d0) = 5;
    /* ST_CALLSITE[004EBF2F]: CALL 0x00403616; direct=00403616 TLOBaseTy::sub_004CBF70 */
    st::fn_00403616(static_cast<TLOBaseTy *>(this));
    /* ST_CALLSITE[004EBF38]: CALL 0x00402cf7; direct=00402CF7 TLOBaseTy::RotateSpr */
    st::fn_00402CF7(static_cast<TLOBaseTy *>(this),0);
    if (STField<int>(this,0x5ac) == 0x52) {
      iVar1 = *(int *)this;
      /* ST_CALLSITE[004EBF58]: CALL 0x004049b7; direct=004049B7 LookupRecordByte */
      bVar2 = st::fn_004049B7(STField<char>(this,0x23d));
      /* ST_CALLSITE[004EBF6F]: CALL dword ptr [EDI + 0x90]; [STIndirectCallsiteApplier] exact slot 0x90; mode=structural-presentation; signature=__thiscall;/undefined4;pointer:/void;/undefined4;/undefined4 */
      /* ST_PSEUDO[raw_indirect_call]: expected typed vtable or function-table callback call with the machine-proven calling convention */
      (**(code **)(iVar1 + 0x90))(3,(-(uint)(bVar2 != 2) & 0xffffff3b) + 0x35f);
      return;
    }
    if (STField<int>(this,0x5ac) == 0x5f) {
      /* ST_CALLSITE[004EBF8B]: CALL dword ptr [EDX + 0x90]; [STIndirectCallsiteApplier] exact slot 0x90; mode=structural-presentation; signature=__thiscall;/undefined4;pointer:/void;/undefined4;/undefined4 */
      STStructuralVirtualCall<undefined4>(this, 0x90, 3, 0x3b2);
    }
  }
  return;
}

// 004EBFD0 FUN_004ebfd0
#line 4 "decomp/ST.exe/functions/004EBFD0/decomp.c"
void __thiscall st::fn_004EBFD0(void *this,int *param_1,int *param_2,int *param_3,undefined4 *param_4)

{
  *param_1 = STField<int>(this,0x5b0) * 0xc9 + 0xdc;
  *param_2 = STField<int>(this,0x5b4) * 0xc9 + 100;
  *param_3 = STField<int>(this,0x5b8) * 0xc9 + 0x3c;
  *param_4 = 0x5a;
  return;
}

// 004EC2A0 FUN_004ec2a0
#line 4 "decomp/ST.exe/functions/004EC2A0/decomp.c"
/* [STAbiConsistencyApplier] machine_parameter_pointer_role target=parameter:0: parameter=/void *32
   Evidence: generic machine-word parameter reaches only unscaled address bases: direct_reads=1,
   pointer_dereferences=8, scalar_uses=0; sites=004EC2A6 dereference: MOV EAX,dword ptr [ESI +
   0x1f1] | 004EC2B5 dereference: MOV EAX,dword ptr [ESI + 0x4d0] | 004EC2CE dereference: MOV
   EAX,dword ptr [ESI + 0x1f5] | 004EC2F1 dereference: MOV EDX,dword ptr [ESI + 0x1f5] | 004EC30F
   dereference: MOV EDX,dword ptr [ESI + 0x1f5] | 004EC357 dereference: MOV ECX,dword ptr [ESI +
   0x5ff] | 004EC368 dereference: MOV ECX,dword ptr [ESI + 0x5ff] | 004EC37C dereference: MOV
   ECX,dword ptr [ESI + 0x5ff] */

undefined4 __fastcall st::fn_004EC2A0(RecoveredRecordView_004EC2A0_85163159 *param_1)

{
  int iVar2;
  int iVar1;
  uint uVar3;

  if (((param_1->field_01F1 & 0x4000) != 0) &&
     (((iVar2 = param_1->field_04D0, iVar2 == 3 || (iVar2 == 4)) || (iVar2 == 5)))) {
    if (param_1->field_01F5->field_0154 < param_1->field_01F5->field_0158) {

      iVar2 = st::fn_004042AF(&param_1->field_0x1d5,'\t');
      if (iVar2 < param_1->field_01F5->field_0154 + 2) {
        return 0;
      }
    }
    else {

      iVar2 = st::fn_004042AF(&param_1->field_0x1d5,'\t');
      if (param_1->field_01F5->field_0154 + -2 < iVar2) {
        return 0;
      }
    }

    iVar1 = st::fn_0040581C();
    uVar3 = 0;
    switch(iVar1) {
    case 0:
      uVar3 = DAT_0079aa90;
      break;
    case 1:
      uVar3 = DAT_0079aa94;
      break;
    case 2:
      uVar3 = DAT_0079aa98;
      break;
    case 3:
      uVar3 = DAT_0079aa9c;
    }

    st::fn_00401EBA(param_1->field_05FF,0xe,uVar3,uVar3,'\0');
    /* ST_CALLSITE[004EC371]: CALL 0x00401064; direct=00401064 STT3DSprC::SetCurFase */
    st::fn_00401064(param_1->field_05FF,'\x0e',uVar3);
    /* ST_CALLSITE[004EC38B]: CALL 0x00405240; direct=00405240 STT3DSprC::StartShow */
    st::fn_00405240(param_1->field_05FF,0xe,g_playSystem_00802A38->field_00E4);
  }
  return 0;
}

// 004EC400 FUN_004ec400
#line 4 "decomp/ST.exe/functions/004EC400/decomp.c"
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4 __fastcall st::fn_004EC400(RecoveredRecordView_004EC400_1F183DE9 *param_1)

{
  int iVar1;
  int iVar2;
  int iVar3;

  if (param_1->field_04D0 == 4) {
    if (param_1->field_0514 + 1 <= g_playSystem_00802A38->field_00E4) {
      iVar3 = param_1->field_0504 + 3;
      param_1->field_0514 = g_playSystem_00802A38->field_00E4;
      param_1->field_0510 = param_1->field_0510 + 1;
      param_1->field_0504 = iVar3;
      /* ST_CALLSITE[004EC49E]: CALL 0x004045d9; direct=004045D9 STT3DSprC::sub_004AD3C0 */
      st::fn_004045D9
                (static_cast<STT3DSprC *>(param_1->field_05FF),(float)param_1->field_04FC * _DAT_007904f8 * _DAT_007904f0,
                 (float)param_1->field_0500 * _DAT_007904f8 * _DAT_007904f0,
                 (float)iVar3 * _DAT_007904f8 * _DAT_007904f0 + _DAT_007904fc);
    }
  }
  if ((param_1->field_04D0 == 6) && (param_1->field_0514 + 1 <= g_playSystem_00802A38->field_00E4))
  {
    param_1->field_0514 = g_playSystem_00802A38->field_00E4;
    param_1->field_0510 = param_1->field_0510 + 1;
    iVar1 = param_1->field_04FC;
    iVar2 = param_1->field_05B0 * 0xc9;
    iVar3 = iVar2 + 0xdc;
    if (iVar1 != iVar3) {
      iVar2 = ((iVar2 - iVar1) + 0xdc) / 0x1e;
      if (iVar2 == 0) {
        iVar2 = ((iVar3 <= iVar1) - 1 & 2) - 1;
      }
      param_1->field_04FC = iVar1 + iVar2;
    }
    iVar2 = param_1->field_05B4 * 0xc9;
    iVar1 = param_1->field_0500;
    iVar3 = iVar2 + 100;
    if (iVar1 != iVar3) {
      iVar2 = ((iVar2 - iVar1) + 100) / 0x1e;
      if (iVar2 == 0) {
        iVar2 = ((iVar3 <= iVar1) - 1 & 2) - 1;
      }
      param_1->field_0500 = iVar1 + iVar2;
    }
    iVar2 = param_1->field_05B8 * 0xc9;
    iVar1 = param_1->field_0504;
    iVar3 = iVar2 + -0x28;
    if (iVar1 != iVar3) {
      iVar2 = ((iVar2 - iVar1) + -0x28) / 0x1e;
      if (iVar2 == 0) {
        iVar2 = ((iVar3 <= iVar1) - 1 & 2) - 1;
      }
      param_1->field_0504 = iVar1 + iVar2;
    }
    /* ST_CALLSITE[004EC614]: CALL 0x004045d9; direct=004045D9 STT3DSprC::sub_004AD3C0 */
    st::fn_004045D9
              (static_cast<STT3DSprC *>(param_1->field_05FF),(float)param_1->field_04FC * _DAT_007904f8 * _DAT_007904f0,
               (float)param_1->field_0500 * _DAT_007904f8 * _DAT_007904f0,
               (float)param_1->field_0504 * _DAT_007904f8 * _DAT_007904f0 + _DAT_007904fc);
  }
  return 0;
}

// 004EC6C0 FUN_004ec6c0
#line 4 "decomp/ST.exe/functions/004EC6C0/decomp.c"
undefined4 __stdcall st::fn_004EC6C0(void)

{
  return 1;
}

// 004EC6E0 FUN_004ec6e0
#line 4 "decomp/ST.exe/functions/004EC6E0/decomp.c"
undefined4 __stdcall st::fn_004EC6E0(void)

{
  return 1;
}

// 004EC700 FUN_004ec700
#line 4 "decomp/ST.exe/functions/004EC700/decomp.c"
/* [STSwitchEnumApplier] Switch target param_1 uses
   /SubmarineTitans/Recovered/Enums/Global_sub_004EC700_param_1Enum. Cases:
   CASE_7=7;CASE_8=8;CASE_9=9;CASE_D=13;CASE_E=14

   [STPrototypeApplier] Propagated parameter 3.
   Evidence: 004CAFC0 -> 004EC700 @ 004CB117

   [STPrototypeApplier] Propagated parameter 4.
   Evidence: 004CAFC0 -> 004EC700 @ 004CB117 */

void __thiscall
st::fn_004EC700(void *this,Global_sub_004EC700_param_1Enum param_1,int param_2,uint *param_3,
            uint *param_4)

{
  int iVar1;
  int iVar2;
  uint uVar4;
  int uVar3;
  int iVar5;

  /* ST_CALLSITE[004EC715]: CALL 0x004049b7; direct=004049B7 LookupRecordByte */
  uVar3 = st::fn_004049B7(STField<char>(this,0x23d));
  uVar3 = (int)(byte)uVar3;
  iVar1 = STField<int>(this,0x245);
  iVar5 = uVar3 + -1;
  switch(param_1) {
  case CASE_7:
  case CASE_D:
  case CASE_E:
    iVar2 = STField<int>(this,0x4d0);
    break;
  case CASE_8:
  case CASE_9:
    iVar2 = STField<int>(this,0x4d0);
    break;
  default:
    goto switchD_004ec735_caseD_a;
  }
  if (iVar2 != 3) {
    if ((iVar2 != 4) && (iVar2 != 6)) {
      if (iVar2 == 5) {
        *param_4 = *(uint *)((&PTR_DAT_007b5170)[iVar1] +
                            (param_2 + (iVar5 + STField<int>(this,0x235) * 3) * 4) * 8);
        *param_3 = *(uint *)((&PTR_DAT_007b5170)[iVar1] +
                            (param_2 + (iVar5 + STField<int>(this,0x235) * 3) * 4) * 8 + 4);
        return;
      }
      uVar4 = *(uint *)((&PTR_DAT_007b5170)[iVar1] +
                       (param_2 + (iVar5 + STField<int>(this,0x235) * 3) * 4) * 8);
      *param_4 = uVar4;
      *param_3 = uVar4;
      return;
    }
    uVar4 = *(uint *)((&PTR_DAT_007b5170)[iVar1] +
                     (param_2 + (iVar5 + STField<int>(this,0x235) * 3) * 4) * 8 + 4);
    *param_4 = uVar4;
    *param_3 = uVar4;
    return;
  }
switchD_004ec735_caseD_a:
  *param_3 = *(uint *)((&PTR_DAT_007b5170)[iVar1] +
                      (param_2 + (iVar5 + STField<int>(this,0x235) * 3) * 4) * 8);
  *param_4 = *(uint *)((&PTR_DAT_007b5170)[iVar1] +
                      (param_2 + (iVar5 + STField<int>(this,0x235) * 3) * 4) * 8 + 4);
  return;
}

// 004EC900 FUN_004ec900
#line 4 "decomp/ST.exe/functions/004EC900/decomp.c"
/* [STSwitchEnumApplier] Switch target param_1 uses
   /SubmarineTitans/Recovered/Enums/Global_sub_004EC900_param_1Enum. Cases:
   CASE_8=8;CASE_9=9;CASE_D=13;CASE_E=14

   [STPrototypeApplier] Propagated parameter 3.
   Evidence: 004CAFC0 -> 004EC900 @ 004CB13A

   [STPrototypeApplier] Propagated parameter 4.
   Evidence: 004CAFC0 -> 004EC900 @ 004CB13A */

void __thiscall
st::fn_004EC900(void *this,Global_sub_004EC900_param_1Enum param_1,int param_2,uint *param_3,
            uint *param_4)

{
  int iVar1;
  int iVar2;
  uint uVar4;
  int uVar3;
  int iVar5;

  /* ST_CALLSITE[004EC915]: CALL 0x004049b7; direct=004049B7 LookupRecordByte */
  uVar3 = st::fn_004049B7(STField<char>(this,0x23d));
  uVar3 = (int)(byte)uVar3;
  iVar1 = STField<int>(this,0x245);
  iVar5 = uVar3 + -1;
  switch(param_1) {
  case CASE_8:
  case CASE_9:
  case CASE_D:
  case CASE_E:
    iVar2 = STField<int>(this,0x4d0);
    if (iVar2 != 3) {
      if ((iVar2 != 4) && (iVar2 != 6)) {
        if (iVar2 == 5) {
          *param_4 = *(uint *)((&PTR_DAT_007b5170)[iVar1] +
                              (param_2 + (iVar5 + STField<int>(this,0x235) * 3) * 4) * 8);
          *param_3 = *(uint *)((&PTR_DAT_007b5170)[iVar1] +
                              (param_2 + (iVar5 + STField<int>(this,0x235) * 3) * 4) * 8 + 4);
          return;
        }
        uVar4 = *(uint *)((&PTR_DAT_007b5170)[iVar1] +
                         (param_2 + (iVar5 + STField<int>(this,0x235) * 3) * 4) * 8);
        *param_4 = uVar4;
        *param_3 = uVar4;
        return;
      }
      uVar4 = *(uint *)((&PTR_DAT_007b5170)[iVar1] +
                       (param_2 + (iVar5 + STField<int>(this,0x235) * 3) * 4) * 8 + 4);
      *param_4 = uVar4;
      *param_3 = uVar4;
      return;
    }
  }
  *param_3 = *(uint *)((&PTR_DAT_007b5170)[iVar1] +
                      (param_2 + (iVar5 + STField<int>(this,0x235) * 3) * 4) * 8);
  *param_4 = *(uint *)((&PTR_DAT_007b5170)[iVar1] +
                      (param_2 + (iVar5 + STField<int>(this,0x235) * 3) * 4) * 8 + 4);
  return;
}

// 004ECAC0 FUN_004ecac0
#line 4 "decomp/ST.exe/functions/004ECAC0/decomp.c"
/* [STAbiConsistencyApplier] machine_parameter_pointer_role target=parameter:0: parameter=/void *32
   Evidence: generic machine-word parameter reaches only unscaled address bases: direct_reads=1,
   pointer_dereferences=3, scalar_uses=0; sites=004ECAC7 dereference: MOV EAX,dword ptr [ESI + 0x24]
   | 004ECAF0 dereference: MOV ECX,dword ptr [ESI + 0x24] | 004ECB0B dereference: MOV ESI,dword ptr
   [ESI + 0x24] */

undefined4 __fastcall st::fn_004ECAC0(RecoveredRecord_004ECAC0_58E78526 *param_1)

{
  DArrayTy *pDVar1;
  RecoveredRecord_004ECAC0_58E78526 *local_8;

  if (g_packedRecords_A62x8[param_1->field_0024].field1975_0x9f2 == nullptr) {
    local_8 = param_1;
    pDVar1 = st::fn_006AE290(nullptr,10,4,10);
    g_packedRecords_A62x8[param_1->field_0024].field1975_0x9f2 = pDVar1;
  }
  local_8 = param_1;

  st::fn_006AE1C0
            (g_packedRecords_A62x8[param_1->field_0024].field1975_0x9f2,&local_8);
  return 0;
}

// 004ECB60 FUN_004ecb60
#line 4 "decomp/ST.exe/functions/004ECB60/decomp.c"
/* [STPrototypeApplier] Propagated parameter 0.
   Evidence: 004B9A40 -> 004ECB60 @ 004B9B10; TLOBaseTy::sub_004B9A40 this; stable alias ESI */

undefined4 __fastcall st::fn_004ECB60(TLOBaseTy *param_1)

{
  DArrayTy *array;
  uint index;
  TLOBaseTy *local_8;

  array = g_packedRecords_A62x8[(int)param_1->field_0024].field1975_0x9f2;
  if (array != nullptr) {
    index = 0;
    local_8 = param_1;
    if (0 < (int)array->count) {
      do {

        st::fn_006ACC70(array,index,&local_8);
        if (local_8 == param_1) {

          st::fn_006B0C70(g_packedRecords_A62x8[(int)param_1->field_0024].field1975_0x9f2,index);
          break;
        }
        index = index + 1;
        array = g_packedRecords_A62x8[(int)param_1->field_0024].field1975_0x9f2;
      } while ((int)index < (int)array->count);
    }
    if ((g_packedRecords_A62x8[(int)param_1->field_0024].field1975_0x9f2)->count == 0) {
      st::fn_006AE110(g_packedRecords_A62x8[(int)param_1->field_0024].field1975_0x9f2);
      g_packedRecords_A62x8[(int)param_1->field_0024].field1975_0x9f2 = nullptr;
    }
  }
  return 0;
}

// 004ECC70 FUN_004ecc70
#line 4 "decomp/ST.exe/functions/004ECC70/decomp.c"
/* [STPrototypeApplier] Propagated return.
   Evidence: 004ECC70 returns zeroed full register at 004ECC98 @ 004ECCA1 */

uint __fastcall st::fn_004ECC70(RecoveredRecordView_004ECC70_6C1B81DC *param_1)

{
  if (param_1->field_05AC == 0x6f) {
    st::fn_00404192(param_1,8);
  }
  param_1->field_04D0 = 5000;
  param_1->field_04D4 = g_playSystem_00802A38->field_00E4;
  return 0;
}

// 004ECCC0 FUN_004eccc0
#line 4 "decomp/ST.exe/functions/004ECCC0/decomp.c"
/* [STPrototypeApplier] Propagated return.
   Evidence: 004ECCC0 returns zeroed full register at 004ECCD0 @ 004ECCD2 */

uint __fastcall st::fn_004ECCC0(int *param_1)

{
  if (param_1[0x16b] == 0x6f) {
    st::fn_004029F0(reinterpret_cast<RecoveredRecordView_0041D4F0_86521311 *>(param_1));
  }
  return 0;
}

// 004ECCF0 FUN_004eccf0
#line 4 "decomp/ST.exe/functions/004ECCF0/decomp.c"
undefined4 __fastcall st::fn_004ECCF0(RecoveredRecordView_004ECC70_6C1B81DC *param_1)

{
  int iVar2_mg1;
  int iVar2_mg2;
  int iVar1;
  int iVar2;
  longlong lVar3;

  if ((param_1->field_04D4 + 0x19 <= g_playSystem_00802A38->field_00E4) &&
     (param_1->field_04D4 = g_playSystem_00802A38->field_00E4, (int)param_1->field_04D0 < 5000)) {
    lVar3 = st::fn_006B12CC(0x19);
    iVar2 = (int)lVar3;
    lVar3 = st::fn_006B12CC(0x1194);

    iVar2_mg1 = st::fn_006B12A8((int)lVar3,iVar2);
    lVar3 = st::fn_006B12CC(5000);

    iVar2_mg2 = st::fn_006B12A8((int)lVar3,iVar2_mg1);

    iVar1 = st::fn_006B1280(iVar2_mg2);
    iVar2 = param_1->field_04D0 + iVar1;
    param_1->field_04D0 = iVar2;
    if ((4999 < iVar2) && (param_1->field_04D0 = 5000, param_1->field_05AC == 0x73)) {

      st::fn_00401B4A(reinterpret_cast<RecoveredRecordView_004C2C10_0CCE72F6 *>(param_1));
    }
  }
  return 0;
}

// 004ECDD0 FUN_004ecdd0
#line 4 "decomp/ST.exe/functions/004ECDD0/decomp.c"
void __fastcall st::fn_004ECDD0(RecoveredRecord_004ECDD0_65DE505A *param_1)

{
  param_1->field_04D0 = 0;
  param_1->field_0261 = 0;
  return;
}

// 004ECDF0 FUN_004ecdf0
#line 4 "decomp/ST.exe/functions/004ECDF0/decomp.c"
undefined4 __fastcall st::fn_004ECDF0(RecoveredRecordView_004D9BD0_719E5213 *param_1)

{
  int iVar1;

  iVar1 = param_1->field_0245;
  if (iVar1 == 0) {
    if (param_1->field_04D0 != 0) {
      if (param_1->field_04D0 != 1) {
        return 0;
      }
      param_1->field_0261 = 1;
      return 0;
    }
  }
  else {
    if ((iVar1 != 1) && (iVar1 != 6)) {
      return 0;
    }
    param_1->field_04D0 = 0;
  }
  param_1->field_0261 = 0;
  return 0;
}

// 004ECE40 FUN_004ece40
#line 4 "decomp/ST.exe/functions/004ECE40/decomp.c"
undefined4 __fastcall st::fn_004ECE40(TLOBaseTy *param_1)

{
  if (param_1->field_04D0 == CASE_0) {
    param_1->field_04D0 = CASE_1;
    /* ST_CALLSITE[004ECE57]: CALL 0x00401a0f; direct=00401A0F TLOBaseTy::AddSprInit */
    st::fn_00401A0F(param_1);
    /* ST_CALLSITE[004ECE60]: CALL 0x00402cf7; direct=00402CF7 TLOBaseTy::RotateSpr */
    st::fn_00402CF7(param_1,0);
  }
  return 1;
}

// 004ECE80 FUN_004ece80
#line 4 "decomp/ST.exe/functions/004ECE80/decomp.c"
undefined4 __stdcall st::fn_004ECE80(void)

{
  return 0;
}

// 004ED210 FUN_004ed210
#line 4 "decomp/ST.exe/functions/004ED210/decomp.c"
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4 __fastcall st::fn_004ED210(TLOBaseTy *param_1)

{
  uint uVar1;
  short sVar2;
  TLOBaseTy_field_04D0State TVar3;
  int iVar4;
  uint uVar5;
  int iVar6;

  TVar3 = param_1->field_04D0;
  if ((TVar3 == CASE_3) || (TVar3 == CASE_5)) {

    iVar4 = st::fn_004042AF(&param_1->field_01D5,'\x0e');
    if (iVar4 != param_1->field_01F5->field_020C) {
      return 0;
    }
  }
  else {
    if (TVar3 != CASE_4) {
      return 0;
    }
    if (DAT_0079aab8 < 2) {
      return 0;
    }
    if (DAT_0079aab8 <= param_1->field_04D4) {
      return 0;
    }
    if (g_playSystem_00802A38->field_00E4 < (uint)(param_1->field_04DC + param_1->field_04D8)) {
      return 0;
    }
    iVar6 = param_1->field_04D4 + 1;
    param_1->field_04D8 = g_playSystem_00802A38->field_00E4;
    param_1->field_04D4 = iVar6;
    iVar4 = ((st_image_0079AB34 - st_image_0079AB28) * iVar6) / DAT_0079aab8 + st_image_0079AB28;
    uVar5 = ((st_image_0079AB30 - st_image_0079AB24) * iVar6) / DAT_0079aab8 + st_image_0079AB24 +
            (int)param_1->field_0043;
    param_1->field_04E0[0] =
         (int)param_1->field_0041 +
         st_image_0079AB20 + ((st_image_0079AB2C - st_image_0079AB20) * iVar6) / DAT_0079aab8;
    sVar2 = param_1->field_0045;
    param_1->field_04E0[1] = uVar5;
    uVar1 = sVar2 + iVar4;
    param_1->field_04E0[2] = uVar1;
    /* ST_CALLSITE[004ED363]: CALL 0x004045d9; direct=004045D9 STT3DSprC::sub_004AD3C0 */
    st::fn_004045D9
              (reinterpret_cast<STT3DSprC *>(param_1->field_05FF),
               (float)(int)param_1->field_04E0[0] * _DAT_007904f8 * _DAT_007904f0,
               (float)(int)uVar5 * _DAT_007904f8 * _DAT_007904f0,
               (float)(int)uVar1 * _DAT_007904f8 * _DAT_007904f0 + _DAT_007904fc);
    if (param_1->field_04D4 < *(int *)(&DAT_0079aaa8 + param_1->field_04D0 * 4)) {
      return 0;
    }
    /* ST_CALLSITE[004ED381]: CALL 0x00403efe; direct=00403EFE TLOBaseTy::sub_004C4550 */
    st::fn_00403EFE(param_1,nullptr);
  }

  st::fn_00401866(reinterpret_cast<RecoveredRecordView_004D9C80_63C53606 *>(param_1));
  /* ST_CALLSITE[004ED3AE]: CALL 0x00402cf7; direct=00402CF7 TLOBaseTy::RotateSpr */
  st::fn_00402CF7(param_1,0);
  return 0;
}

// 004ED540 CreateBehPanel
#line 4 "decomp/ST.exe/functions/004ED540/decomp.c"
/* [STUnclaimedCodeApplier] Exact function entry recovered from thunk_target.
   Evidence: P:007CA844>00404B01

   [STObjectFactoryApplier] Central object factory for 0x014A (ST_OBJECT_BEH_PANEL).
   Evidence: registry[36] at 007CA840 stores type 0x014A and executable pointer 00404B01; allocation
   size 700 uniquely matches /BehPanelTy */

BehPanelTy * __cdecl st::fn_004ED540(void)

{
  BehPanelTy *this;


  this = STPointerBoundaryCast<BehPanelTy *>(st::fn_006B04D0(700));
  if (this != nullptr) {

    st::fn_006E5FB0(this);
    this->field_005C = 0;
    this->field_0060 = 0xffffffff;
    this->field_0064 = 4;
    this->field_0068 = 0;
    this->field_0172 = 2;
    this->field_0178 = 0;
    this->field_017C = 0;
    this->field_0185 = 0;
    this->field_0189 = 0;
    this->vtable = &st_global_0079AB74;
    this->field_0040 = 0xf7;
    this->field_0048 = 0x8c;
    this->field_003C = 0x3b;
    this->field_0044 = 0;
    this->field_0180 = 1;
    this->field_0184 = 0;
    this->field_01CA = 0;
    this->field_01C6 = 0;
    this->field_01C2 = 0;
    this->field_01BE = 0;
    memset(&this->field_01CE, 0, 0xea); /* compiler bulk-zero initialization */
    this->field_02B8 = nullptr;
    return this;
  }
  return nullptr;
}

// 004EE8E0 CreateBldBoatPanel
#line 4 "decomp/ST.exe/functions/004EE8E0/decomp.c"
/* [STUnclaimedCodeApplier] Exact function entry recovered from thunk_target.
   Evidence: P:007CA8DC>00403571

   [STObjectFactoryApplier] Central object factory for 0x0128 (ST_OBJECT_TYPE_0128).
   Evidence: registry[55] at 007CA8D8 stores type 0x0128 and executable pointer 00403571; allocation
   size 662 has no unique current class-layout match */

BldBoatPanelTy * __cdecl st::fn_004EE8E0(void)

{
  BldBoatPanelTy *this;
  uint *puVar2;
  this = STPointerBoundaryCast<BldBoatPanelTy *>(st::fn_006B04D0(0x296));
  if (this != nullptr) {

    st::fn_006E5FB0(this);
    this->field_005C = 0;
    this->field_0060 = 0xffffffff;
    this->field_0064 = 4;
    this->field_0068 = 0;
    this->field_0172 = 2;
    this->field_0178 = 0;
    this->field_017C = 0;
    this->field_0184 = nullptr;
    this->field_0190 = nullptr;
    this->field_0188 = nullptr;
    this->field_019D = 0;
    this->field_0180 = 0;
    this->field_01A1 = 0;
    this->field_01A5 = 0;
    this->field_01A9 = 0;
    this->field_01AD = 0;
    this->field_01B1 = 0;
    puVar2 = reinterpret_cast<uint *>(&this->field_01B5);
    memset(puVar2, 0, 0xc3); /* compiler bulk-zero initialization */
    puVar2 = reinterpret_cast<uint *>(((byte *)puVar2 + 0xc0));
    this->field_0199 = 0;
    this->field_0279 = 1;
    this->field_0278 = 0;
    this->vtable = &st_global_0079ABA0;
    this->field_003C = 0x1c7;
    this->field_0044 = 0;
    this->field_0040 = 0x13d;
    this->field_0048 = 0x78;
    this->field_0194 = 0;
    this->field_0195 = 0;
    this->field_028A = nullptr;
    this->field_028E = nullptr;
    this->field_0292 = 0;
    this->field_027A = 0;
    this->field_027E = 0;
    this->field_0282 = 0;
    this->field_0286 = 0;
    return this;
  }
  return nullptr;
}

// 004EEF20 FUN_004eef20
#line 4 "decomp/ST.exe/functions/004EEF20/decomp.c"
void __fastcall st::fn_004EEF20(RecoveredRecordView_004EEF20_EAA30B4A *param_1)

{
  uint *puVar1;
  int iVar2;

  if ((uint *)param_1->field_028A != 0) {
    st::fn_00710560((uint *)param_1->field_028A);
    param_1->field_028A = 0;
  }
  if (param_1->field_0292 != 0) {
    st::fn_006E56B0(param_1->field_000C,param_1->field_0292);
  }
  param_1->field_0292 = 0;
  puVar1 = reinterpret_cast<uint *>(&param_1->field_0x27a);
  iVar2 = 4;
  do {
    if ((DArrayTy *)*puVar1 != nullptr) {
      st::fn_006AE110((DArrayTy *)*puVar1);
      *puVar1 = 0;
    }
    puVar1 = puVar1 + 1;
    iVar2 = iVar2 + -1;
  } while (iVar2 != 0);
  g_bldBoatPanel_0080167C = nullptr;
  return;
}

// 004EF5F0 FUN_004ef5f0
#line 4 "decomp/ST.exe/functions/004EF5F0/decomp.c"
char __cdecl st::fn_004EF5F0(AnonShape_004EF5F0_1FA558EC *param_1)

{
  AnonNested_004EF5F0_0014_2E827CED *pAVar1;
  char cVar2;
  bool bVar3;

  bVar3 = false;
  cVar2 = '\b';
  pAVar1 = param_1->field_0014;
  switch(pAVar1->field_0000) {
  case 1:
    cVar2 = '\b';
    break;
  case 2:
    cVar2 = '\n';
    break;
  case 3:
    cVar2 = '\f';
    break;
  case 4:
    cVar2 = '\x06';
  }
  switch(pAVar1->field_0004) {
  case 0:
  case 2:
    return cVar2;
  case 1:
    return cVar2 + '\x01';
  case 3:
    bVar3 = pAVar1->field_0008 != 0;
  }
  return bVar3 + cVar2;
}

// 004EFA40 CreateBldLabPanel
#line 4 "decomp/ST.exe/functions/004EFA40/decomp.c"
/* [STUnclaimedCodeApplier] Exact function entry recovered from thunk_target.
   Evidence: P:007CA8F4>0040184D

   [STObjectFactoryApplier] Central object factory for 0x0151 (ST_OBJECT_BLD_LAB_PANEL).
   Evidence: registry[58] at 007CA8F0 stores type 0x0151 and executable pointer 0040184D; allocation
   size 638 uniquely matches /BldLabPanelTy */

BldLabPanelTy * __cdecl st::fn_004EFA40(void)

{
  BldLabPanelTy *this;
  uint *puVar2;
  this = STPointerBoundaryCast<BldLabPanelTy *>(st::fn_006B04D0(0x27e));
  if (this != nullptr) {

    st::fn_006E5FB0(this);
    this->field_005C = 0;
    this->field_0060 = 0xffffffff;
    this->field_0064 = 4;
    this->field_0068 = 0;
    this->field_0172 = 2;
    this->field_0178 = 0;
    this->field_017C = 0;
    this->field_0184 = nullptr;
    this->field_0190 = nullptr;
    this->field_0188 = nullptr;
    this->field_019D = 0;
    this->field_0180 = 0;
    this->field_01A1 = 0;
    this->field_01A5 = 0;
    this->field_01A9 = 0;
    this->field_01AD = 0;
    this->field_01B1 = 0;
    puVar2 = reinterpret_cast<uint *>(&this->field_01B5);
    memset(puVar2, 0, 0xc3); /* compiler bulk-zero initialization */
    puVar2 = reinterpret_cast<uint *>(((byte *)puVar2 + 0xc0));
    this->field_0199 = 0;
    this->field_0279 = 1;
    this->field_0278 = 0;
    this->vtable = &st_global_0079ABC8;
    this->field_003C = 0x1c7;
    this->field_0044 = 0;
    this->field_0040 = 0x13d;
    this->field_0048 = 0x78;
    this->field_0194 = 0;
    this->field_0195 = 0;
    this->field_027A = nullptr;
    return this;
  }
  return nullptr;
}
