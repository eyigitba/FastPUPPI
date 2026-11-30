"""
perfNano step of the SampleFactory chain chain_Phase2Spring24LHEGS_PU200-INFP_perfNano_withLHE (same release,
same topic branch and FastPUPPI branch, same customisations), plus:
  - the GMT tracker muons re-emulated as in FastPUPPI 17_0_X (stubs re-emulated from the muon trigger primitives,
    gmtTkMuons with the L1 TTTracks), written as
      TkMu        : the table of addTkMuon() in FastPUPPI 17_0_X (identical variables)
      L1gmtTkMuon : the same muons with the Phase-2 L1 nanoAOD variables (DPGAnalysis/Phase2L1TNanoAOD
                    gmtTkMuTable) including the vloose/loose/medium/tight ID bits of hwQual, as in the analysis samples
  - the vertex z (z0) and dxy of the L1 PF candidates in the L1PFCands table

Usage:
    cmsRun runPerfNanoTkMu.py inputFiles=file:inputs140X_0.root outputFile=perfNano_0.root [maxEvents=N] [skipEvents=K]
"""
import FWCore.ParameterSet.Config as cms
from FWCore.ParameterSet.VarParsing import VarParsing
from PhysicsTools.NanoAOD.common_cff import Var

from FastPUPPI.NtupleProducer.runPerformanceNTuple import *  # noqa: F401,F403  (process + customisation functions)

opts = VarParsing("analysis")
opts.outputFile = "perfNano.root"
opts.register("skipEvents", 0, VarParsing.multiplicity.singleton, VarParsing.varType.int,
              "events to skip at the start of the input (to split large input files into chunks)")
opts._tagOrder = []  # no "_numEventN" suffix on the output name
opts.parseArguments()

# --- customisations of the chain's perfNano step (unchanged)
noResp()
addTkEG()
addHGCalTPs()
addStaEG()
addDecodedTk()
addDecodedCalo()
addLHEPart()
addGenLep([11, 13, 22])
addGenPi()
saveCands()
saveGenCands()
addGenJetFlavourTable()

# --- GMT tracker muons, as in FastPUPPI 17_0_X (p2l1pfp/FastPUPPI, runPerformanceNTuple.py): the GMT stubs are
#     re-emulated from the muon trigger primitives (gmtStubs, default inputs) and fed to gmtTkMuons. The two cfi's
#     are identical in CMSSW_15_1_0_pre4 and CMSSW_17_0_0_pre2.
from L1Trigger.Phase2L1GMT.gmtStubs_cfi import gmtStubs
from L1Trigger.Phase2L1GMT.gmtTkMuons_cfi import gmtTkMuons
process.l1tTkStubsGmt = gmtStubs.clone()
process.l1tTkMuonsGmt = gmtTkMuons.clone(srcStubs=cms.InputTag("l1tTkStubsGmt", "tps"))
process.extraPFStuff.add(process.l1tTkStubsGmt, process.l1tTkMuonsGmt)


def LazyVar(expr, valtype, doc=None, precision=-1):
    return Var(expr, valtype, doc, precision, lazyEval=True)


# TkMu table: identical to addTkMuon() of FastPUPPI 17_0_X
process.tkMuTable = cms.EDProducer("SimpleCandidateFlatTableProducer",
    src=cms.InputTag("l1tTkMuonsGmt"),
    cut=cms.string(""),
    name=cms.string("TkMu"),
    doc=cms.string("TrackerMuons from GMT"),
    singleton=cms.bool(False),
    extension=cms.bool(False),
    variables=cms.PSet(
        pt=LazyVar("phPt()", float),
        eta=LazyVar("phEta()", float),
        phi=LazyVar("phPhi()", float),
        mass=LazyVar("0.10566", float),
        z0=LazyVar("phZ0()", float, doc="Z coordinate of the reconstructed production vertex"),
        dxy=LazyVar("phD0()", float, doc="transverse impact parameter"),
        charge=LazyVar("phCharge()", int, doc="charge"),
        quality=LazyVar("hwQual()", int, doc="quality (TBD)"),
        hwPt=LazyVar("hwPt()", int),
        hwEta=LazyVar("hwEta()", int),
        hwPhi=LazyVar("hwPhi()", int),
        hwZ0=LazyVar("hwZ0()", int),
        hwD0=LazyVar("hwD0()", int),
        hwCharge=LazyVar("hwCharge()", int),
        hwIsoSum=LazyVar("hwIsoSum()", int),
        hwIsoSumAp=LazyVar("hwIsoSumAp()", int),
    ),
)
process.extraPFStuff.add(process.tkMuTable)

# L1gmtTkMuon table: the same muons with the Phase-2 L1 nanoAOD variables and ID bits (as in the analysis samples)
process.gmtTkMuTable = cms.EDProducer(
    "SimpleTriggerL1TrackerMuonFlatTableProducer",
    src=cms.InputTag("l1tTkMuonsGmt"),
    name=cms.string("L1gmtTkMuon"),
    doc=cms.string("GMT Tk Muons, origin: GMT (re-emulated from inputs140X)"),
    cut=cms.string(""),
    variables=cms.PSet(
        chargeNoPh=Var("charge", int, doc="charge id"),
        charge=Var("phCharge", int, doc="charge id"),
        pt=Var("phPt()", float),
        eta=Var("phEta()", float),
        phi=Var("phPhi()", float),
        z0=Var("phZ0()", float),
        d0=Var("phD0()", float),
        iso=Var("phIso()", float, doc="isolation (physical)"),
        hwPt=Var("hwPt()", int, doc="hardware pt"),
        hwEta=Var("hwEta()", int, doc="hardware eta"),
        hwPhi=Var("hwPhi()", int, doc="hardware phi"),
        hwQual=Var("hwQual()", int, doc="hardware qual"),
        hwIso=Var("hwIso()", int, doc="hardware iso"),
        hwBeta=Var("hwBeta()", int, doc="hardware beta"),
        vlooseId=Var("test_bit(hwQual(),0)", bool, doc="VLoose ID, bit 0 of hwQual"),
        looseId=Var("test_bit(hwQual(),1)", bool, doc="Loose ID, bit 1 of hwQual"),
        mediumId=Var("test_bit(hwQual(),2)", bool, doc="Medium ID, bit 2 of hwQual"),
        tightId=Var("test_bit(hwQual(),3)", bool, doc="Tight ID, bit 3 of hwQual"),
    ),
)
process.extraPFStuff.add(process.gmtTkMuTable)

# --- PF candidate vertex z and dxy
process.l1pfcandTable.moreVariables.z0 = cms.string("z0()")
process.l1pfcandTable.moreVariables.dxy = cms.string("dxy()")

# --- input / output / events from the command line
process.source.fileNames = cms.untracked.vstring(opts.inputFiles)
process.source.skipEvents = cms.untracked.uint32(opts.skipEvents)
process.maxEvents.input = cms.untracked.int32(opts.maxEvents)
process.outnano.fileName = cms.untracked.string(opts.outputFile)
process.TFileService.fileName = cms.string(opts.outputFile.replace(".root", "_perfTuple.root"))
process.MessageLogger.cerr.FwkReport.reportEvery = 100
