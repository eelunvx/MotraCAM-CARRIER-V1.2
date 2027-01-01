import sys; sys.path.insert(0,'/work/scripts'); import pcbnew
P='/work/kicad/V1.2/MotraCAM-CARRIER-V1.2.kicad_pcb'; b=pcbnew.LoadBoard(P)
rem=[t for t in b.GetTracks() if t.GetNetname() in ('CM0_nRPIBOOT',)]
for t in rem: b.Remove(t)
b.Save(P); print('removed',len(rem))
