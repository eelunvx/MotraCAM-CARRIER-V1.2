import pcbnew
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb');ds=b.GetDesignSettings()
for a in ['m_ViasMinSize','m_MinThroughDrill','m_TrackMinWidth','m_HoleClearance','m_HoleToHoleMin','m_CopperEdgeClearance','m_ViasMinAnnularWidth']:
 try: print(a,pcbnew.ToMM(getattr(ds,a)))
 except Exception as e: print(a,e)
