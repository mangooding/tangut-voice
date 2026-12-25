import espeakng_loader as loader, ctypes as c, numpy as np
lib=loader.load_library()
sr=lib.espeak_Initialize(2,0,loader.get_data_path().encode(),0)
@c.CFUNCTYPE(c.c_int,c.POINTER(c.c_int16),c.c_int,c.c_void_p)
def cb(w,n,e):
 if n and w: waves.append(np.ctypeslib.as_array(w,(n,)).copy())
 return 0
lib.espeak_SetSynthCallback(cb)
lib.espeak_TextToPhonemes.restype=c.c_char_p
def synth(voice,ph,speed=112):
 global waves
 waves=[]
 assert lib.espeak_SetVoiceByName(voice.encode())==0
 lib.espeak_SetParameter(1,speed,0)
 lib.espeak_SetParameter(3,53,0)
 txt=('[['+ph+']]').encode()
 arg=c.c_char_p(txt)
 ipa=lib.espeak_TextToPhonemes(c.byref(arg),1,2).decode()
 assert lib.espeak_Synth(txt,len(txt)+1,0,1,0,1|0x100,None,None)==0
 return np.concatenate(waves)/32768,ipa
synth("en","m'a") # initialize phoneme parser before IPA inspection
