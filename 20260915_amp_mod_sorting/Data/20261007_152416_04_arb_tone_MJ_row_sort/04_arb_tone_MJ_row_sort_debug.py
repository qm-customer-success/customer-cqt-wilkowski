
# Single QUA script generated at 2026-10-07 15:24:28.049160
# QUA library version: 1.4.1


from qm import CompilerOptionArguments
from qm.qua import *

with program() as prog:
    r2 = declare_output_stream("client", stream_id='r2')
    r3 = declare_output_stream("client", stream_id='r3')
    r4 = declare_output_stream("client", stream_id='r4')
    r5 = declare_output_stream("client", stream_id='r5')
    r6 = declare_output_stream("client", stream_id='r6')
    r7 = declare_output_stream("client", stream_id='r7')
    r8 = declare_output_stream("client", stream_id='r8')
    r9 = declare_output_stream("client", stream_id='r9')
    r10 = declare_output_stream("client", stream_id='r10')
    r11 = declare_output_stream("client", stream_id='r11')
    r12 = declare_output_stream("client", stream_id='r12')
    r13 = declare_output_stream("client", stream_id='r13')
    r14 = declare_output_stream("client", stream_id='r14')
    r15 = declare_output_stream("client", stream_id='r15')
    r16 = declare_output_stream("client", stream_id='r16')
    atr_r1 = declare_output_stream("client", stream_id='atr_r1', adc_trace=True)
    v1 = declare(int, )
    a1 = declare(int, value=[0, 0, 0, 1, 1, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0])
    a2 = declare(int, value=[0, 0, 0, 88000000, 90666666, 93333333, 96000000, 98666666, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 88000000, 90666666, 93333333, 96000000, 98666666, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 88000000, 90666666, 93333333, 96000000, 98666666, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 88000000, 90666666, 93333333, 96000000, 98666666, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 88000000, 90666666, 93333333, 96000000, 98666666, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 88000000, 90666666, 93333333, 96000000, 98666666, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 88000000, 90666666, 93333333, 96000000, 98666666, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 88000000, 90666666, 93333333, 96000000, 98666666, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 88000000, 90666666, 93333333, 96000000, 98666666, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 88000000, 90666666, 93333333, 96000000, 98666666, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 88000000, 90666666, 93333333, 96000000, 98666666, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 88000000, 90666666, 93333333, 96000000, 98666666, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 88000000, 90666666, 93333333, 96000000, 98666666, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 88000000, 90666666, 93333333, 96000000, 98666666, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 88000000, 90666666, 93333333, 96000000, 98666666, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 88000000, 90666666, 93333333, 96000000, 98666666, 0, 0, 0, 0, 0, 0, 0, 0])
    a3 = declare(int, value=[80000000, 82666666, 85333333, 88000000, 90666666, 93333333, 96000000, 98666666, 101333333, 104000000, 106666666, 109333333, 112000000, 114666666, 117333333, 120000000])
    a4 = declare(int, value=[80000000, 82666666, 85333333, 88000000, 90666666, 93333333, 96000000, 98666666, 101333333, 104000000, 106666666, 109333333, 112000000, 114666666, 117333333, 120000000])
    a5 = declare(int, value=[0, 1, 1, 1, 0, 0, 0, 1, 1, 1, 0, 1, 1, 0, 0, 0, 0, 1, 1, 0, 1, 0, 0, 0, 1, 1, 0, 1, 1, 0, 1, 0, 0, 1, 1, 1, 0, 0, 1, 1, 0, 1, 0, 1, 0, 1, 0, 1, 1, 0, 1, 1, 1, 1, 1, 1, 0, 0, 0, 0, 0, 0, 1, 0, 0, 1, 0, 1, 0, 1, 1, 0, 0, 1, 1, 1, 1, 0, 0, 0, 1, 1, 0, 0, 0, 0, 1, 1, 1, 1, 0, 1, 1, 1, 1, 1, 1, 1, 0, 0, 0, 1, 0, 1, 1, 0, 1, 1, 0, 0, 0, 0, 1, 1, 1, 1, 1, 0, 1, 1, 1, 1, 0, 0, 0, 1, 1, 1, 0, 1, 1, 0, 0, 0, 1, 0, 1, 1, 0, 1, 1, 0, 1, 0, 0, 0, 1, 1, 0, 0, 1, 0, 0, 1, 1, 0, 1, 1, 0, 1, 0, 1, 1, 1, 0, 1, 0, 0, 0, 1, 1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 0, 0, 1, 1, 0, 1, 1, 1, 1, 0, 0, 1, 1, 1, 0, 0, 1, 1, 1, 1, 1, 0, 0, 1, 1, 0, 0, 1, 0, 0, 1, 1, 1, 0, 1, 0, 0, 1, 1, 1, 1, 1, 0, 0, 0, 0, 1, 0, 1, 1, 1, 1, 1, 1, 0, 1, 0, 0, 1, 0, 1, 1, 1, 0, 0, 1, 1, 1, 1, 1, 0, 0, 1, 0, 0, 1])
    a6 = declare(int, size=16)
    a7 = declare(int, size=16)
    a8 = declare(int, size=16)
    v2 = declare(int, )
    v3 = declare(int, )
    v4 = declare(int, )
    a9 = declare(int, size=3)
    a10 = declare(int, size=14)
    a11 = declare(int, size=14)
    v5 = declare(int, )
    v6 = declare(int, )
    v7 = declare(fixed, )
    v8 = declare(fixed, )
    v9 = declare(int, )
    v10 = declare(fixed, )
    v11 = declare(fixed, )
    v12 = declare(fixed, )
    v13 = declare(fixed, )
    v14 = declare(fixed, )
    v15 = declare(fixed, )
    v16 = declare(fixed, )
    v17 = declare(fixed, )
    v18 = declare(fixed, )
    v19 = declare(fixed, )
    v20 = declare(fixed, )
    v21 = declare(fixed, )
    v22 = declare(fixed, )
    v23 = declare(fixed, )
    v24 = declare(fixed, )
    v25 = declare(fixed, )
    v26 = declare(fixed, )
    v27 = declare(fixed, )
    v28 = declare(fixed, )
    v29 = declare(fixed, )
    v30 = declare(fixed, )
    v31 = declare(fixed, )
    v32 = declare(fixed, )
    v33 = declare(int, )
    v34 = declare(fixed, )
    v35 = declare(fixed, )
    v36 = declare(fixed, )
    v37 = declare(fixed, )
    v38 = declare(fixed, )
    v39 = declare(fixed, )
    v40 = declare(fixed, )
    v41 = declare(fixed, )
    v42 = declare(fixed, )
    v43 = declare(fixed, )
    v44 = declare(fixed, )
    v45 = declare(fixed, )
    v46 = declare(fixed, )
    v47 = declare(fixed, )
    v48 = declare(fixed, )
    v49 = declare(fixed, )
    v50 = declare(fixed, )
    v51 = declare(fixed, )
    v52 = declare(fixed, )
    v53 = declare(fixed, )
    v54 = declare(fixed, )
    v55 = declare(fixed, )
    v56 = declare(fixed, )
    v57 = declare(int, )
    v58 = declare(fixed, )
    v59 = declare(fixed, )
    v60 = declare(fixed, )
    v61 = declare(fixed, )
    v62 = declare(fixed, )
    v63 = declare(fixed, )
    v64 = declare(fixed, )
    v65 = declare(fixed, )
    v66 = declare(fixed, )
    v67 = declare(fixed, )
    v68 = declare(fixed, )
    v69 = declare(fixed, )
    v70 = declare(fixed, )
    v71 = declare(fixed, )
    v72 = declare(fixed, )
    v73 = declare(fixed, )
    v74 = declare(fixed, )
    v75 = declare(fixed, )
    v76 = declare(fixed, )
    v77 = declare(fixed, )
    v78 = declare(fixed, )
    v79 = declare(fixed, )
    v80 = declare(fixed, )
    v81 = declare(int, )
    v82 = declare(fixed, )
    v83 = declare(fixed, )
    v84 = declare(fixed, )
    v85 = declare(fixed, )
    v86 = declare(fixed, )
    v87 = declare(fixed, )
    v88 = declare(fixed, )
    v89 = declare(fixed, )
    v90 = declare(fixed, )
    v91 = declare(fixed, )
    v92 = declare(fixed, )
    v93 = declare(fixed, )
    v94 = declare(fixed, )
    v95 = declare(fixed, )
    v96 = declare(fixed, )
    v97 = declare(fixed, )
    v98 = declare(fixed, )
    v99 = declare(fixed, )
    v100 = declare(fixed, )
    v101 = declare(fixed, )
    v102 = declare(fixed, )
    v103 = declare(fixed, )
    v104 = declare(fixed, )
    v105 = declare(int, )
    v106 = declare(fixed, )
    v107 = declare(fixed, )
    v108 = declare(fixed, )
    v109 = declare(fixed, )
    v110 = declare(fixed, )
    v111 = declare(fixed, )
    v112 = declare(fixed, )
    v113 = declare(fixed, )
    v114 = declare(fixed, )
    v115 = declare(fixed, )
    v116 = declare(fixed, )
    v117 = declare(fixed, )
    v118 = declare(fixed, )
    v119 = declare(fixed, )
    v120 = declare(fixed, )
    v121 = declare(fixed, )
    v122 = declare(fixed, )
    v123 = declare(fixed, )
    v124 = declare(fixed, )
    v125 = declare(fixed, )
    v126 = declare(fixed, )
    v127 = declare(fixed, )
    v128 = declare(fixed, )
    v129 = declare(int, )
    v130 = declare(fixed, )
    v131 = declare(fixed, )
    v132 = declare(fixed, )
    v133 = declare(fixed, )
    v134 = declare(fixed, )
    v135 = declare(fixed, )
    v136 = declare(fixed, )
    v137 = declare(fixed, )
    v138 = declare(fixed, )
    v139 = declare(fixed, )
    v140 = declare(fixed, )
    v141 = declare(fixed, )
    v142 = declare(fixed, )
    v143 = declare(fixed, )
    v144 = declare(fixed, )
    v145 = declare(fixed, )
    v146 = declare(fixed, )
    v147 = declare(fixed, )
    v148 = declare(fixed, )
    v149 = declare(fixed, )
    v150 = declare(fixed, )
    v151 = declare(fixed, )
    v152 = declare(fixed, )
    v153 = declare(int, )
    v154 = declare(fixed, )
    v155 = declare(fixed, )
    v156 = declare(fixed, )
    v157 = declare(fixed, )
    v158 = declare(fixed, )
    v159 = declare(fixed, )
    v160 = declare(fixed, )
    v161 = declare(fixed, )
    v162 = declare(fixed, )
    v163 = declare(fixed, )
    v164 = declare(fixed, )
    v165 = declare(fixed, )
    v166 = declare(fixed, )
    v167 = declare(fixed, )
    v168 = declare(fixed, )
    v169 = declare(fixed, )
    v170 = declare(fixed, )
    v171 = declare(fixed, )
    v172 = declare(fixed, )
    v173 = declare(fixed, )
    v174 = declare(fixed, )
    v175 = declare(fixed, )
    v176 = declare(fixed, )
    v177 = declare(int, )
    v178 = declare(fixed, )
    v179 = declare(fixed, )
    v180 = declare(fixed, )
    v181 = declare(fixed, )
    v182 = declare(fixed, )
    v183 = declare(fixed, )
    v184 = declare(fixed, )
    v185 = declare(fixed, )
    v186 = declare(fixed, )
    v187 = declare(fixed, )
    v188 = declare(fixed, )
    v189 = declare(fixed, )
    v190 = declare(fixed, )
    v191 = declare(fixed, )
    v192 = declare(fixed, )
    v193 = declare(fixed, )
    v194 = declare(fixed, )
    v195 = declare(fixed, )
    v196 = declare(fixed, )
    v197 = declare(fixed, )
    v198 = declare(fixed, )
    v199 = declare(fixed, )
    v200 = declare(fixed, )
    v201 = declare(int, )
    v202 = declare(fixed, )
    v203 = declare(fixed, )
    v204 = declare(fixed, )
    v205 = declare(fixed, )
    v206 = declare(fixed, )
    v207 = declare(fixed, )
    v208 = declare(fixed, )
    v209 = declare(fixed, )
    v210 = declare(fixed, )
    v211 = declare(fixed, )
    v212 = declare(fixed, )
    v213 = declare(fixed, )
    v214 = declare(fixed, )
    v215 = declare(fixed, )
    v216 = declare(fixed, )
    v217 = declare(fixed, )
    v218 = declare(fixed, )
    v219 = declare(fixed, )
    v220 = declare(fixed, )
    v221 = declare(fixed, )
    v222 = declare(fixed, )
    v223 = declare(fixed, )
    v224 = declare(fixed, )
    v225 = declare(int, )
    v226 = declare(fixed, )
    v227 = declare(fixed, )
    v228 = declare(fixed, )
    v229 = declare(fixed, )
    v230 = declare(fixed, )
    v231 = declare(fixed, )
    v232 = declare(fixed, )
    v233 = declare(fixed, )
    v234 = declare(fixed, )
    v235 = declare(fixed, )
    v236 = declare(fixed, )
    v237 = declare(fixed, )
    v238 = declare(fixed, )
    v239 = declare(fixed, )
    v240 = declare(fixed, )
    v241 = declare(fixed, )
    v242 = declare(fixed, )
    v243 = declare(fixed, )
    v244 = declare(fixed, )
    v245 = declare(fixed, )
    v246 = declare(fixed, )
    v247 = declare(fixed, )
    v248 = declare(fixed, )
    v249 = declare(int, )
    v250 = declare(fixed, )
    v251 = declare(fixed, )
    v252 = declare(fixed, )
    v253 = declare(fixed, )
    v254 = declare(fixed, )
    v255 = declare(fixed, )
    v256 = declare(fixed, )
    v257 = declare(fixed, )
    v258 = declare(fixed, )
    v259 = declare(fixed, )
    v260 = declare(fixed, )
    v261 = declare(fixed, )
    v262 = declare(fixed, )
    v263 = declare(fixed, )
    v264 = declare(fixed, )
    v265 = declare(fixed, )
    v266 = declare(fixed, )
    v267 = declare(fixed, )
    v268 = declare(fixed, )
    v269 = declare(fixed, )
    v270 = declare(fixed, )
    v271 = declare(fixed, )
    v272 = declare(fixed, )
    v273 = declare(int, )
    v274 = declare(fixed, )
    v275 = declare(fixed, )
    v276 = declare(fixed, )
    v277 = declare(fixed, )
    v278 = declare(fixed, )
    v279 = declare(fixed, )
    v280 = declare(fixed, )
    v281 = declare(fixed, )
    v282 = declare(fixed, )
    v283 = declare(fixed, )
    v284 = declare(fixed, )
    v285 = declare(fixed, )
    v286 = declare(fixed, )
    v287 = declare(fixed, )
    v288 = declare(fixed, )
    v289 = declare(fixed, )
    v290 = declare(fixed, )
    v291 = declare(fixed, )
    v292 = declare(fixed, )
    v293 = declare(fixed, )
    v294 = declare(fixed, )
    v295 = declare(fixed, )
    v296 = declare(fixed, )
    v297 = declare(int, )
    v298 = declare(fixed, )
    v299 = declare(fixed, )
    v300 = declare(fixed, )
    v301 = declare(fixed, )
    v302 = declare(fixed, )
    v303 = declare(fixed, )
    v304 = declare(fixed, )
    v305 = declare(fixed, )
    v306 = declare(fixed, )
    v307 = declare(fixed, )
    v308 = declare(fixed, )
    v309 = declare(fixed, )
    v310 = declare(fixed, )
    v311 = declare(fixed, )
    v312 = declare(fixed, )
    v313 = declare(fixed, )
    v314 = declare(fixed, )
    v315 = declare(fixed, )
    v316 = declare(fixed, )
    v317 = declare(fixed, )
    v318 = declare(fixed, )
    v319 = declare(fixed, )
    v320 = declare(fixed, )
    v321 = declare(int, )
    v322 = declare(fixed, )
    v323 = declare(fixed, )
    v324 = declare(fixed, )
    v325 = declare(fixed, )
    v326 = declare(fixed, )
    v327 = declare(fixed, )
    v328 = declare(fixed, )
    v329 = declare(fixed, )
    v330 = declare(fixed, )
    v331 = declare(fixed, )
    v332 = declare(fixed, )
    v333 = declare(fixed, )
    v334 = declare(fixed, )
    v335 = declare(fixed, )
    v336 = declare(fixed, )
    v337 = declare(fixed, )
    v338 = declare(fixed, )
    v339 = declare(fixed, )
    v340 = declare(fixed, )
    v341 = declare(fixed, )
    v342 = declare(fixed, )
    v343 = declare(fixed, )
    v344 = declare(fixed, )
    v345 = declare(int, )
    v346 = declare(fixed, )
    v347 = declare(fixed, )
    v348 = declare(fixed, )
    v349 = declare(fixed, )
    v350 = declare(fixed, )
    v351 = declare(fixed, )
    v352 = declare(fixed, )
    v353 = declare(fixed, )
    v354 = declare(fixed, )
    v355 = declare(fixed, )
    v356 = declare(fixed, )
    v357 = declare(fixed, )
    v358 = declare(fixed, )
    v359 = declare(fixed, )
    v360 = declare(fixed, )
    v361 = declare(fixed, )
    v362 = declare(fixed, )
    v363 = declare(fixed, )
    v364 = declare(fixed, )
    v365 = declare(fixed, )
    v366 = declare(fixed, )
    frame_rotation_2pi(0.0, 'x_tweezer_1')
    frame_rotation_2pi(0.03571428571428571, 'x_tweezer_2')
    frame_rotation_2pi(0.14285714285714285, 'x_tweezer_3')
    frame_rotation_2pi(0.32142857142857145, 'x_tweezer_4')
    frame_rotation_2pi(0.5714285714285714, 'x_tweezer_5')
    frame_rotation_2pi(0.8928571428571429, 'x_tweezer_6')
    frame_rotation_2pi(1.2857142857142858, 'x_tweezer_7')
    frame_rotation_2pi(1.75, 'x_tweezer_8')
    frame_rotation_2pi(2.2857142857142856, 'x_tweezer_9')
    frame_rotation_2pi(2.892857142857143, 'x_tweezer_10')
    frame_rotation_2pi(3.5714285714285716, 'x_tweezer_11')
    frame_rotation_2pi(4.321428571428571, 'x_tweezer_12')
    frame_rotation_2pi(5.142857142857143, 'x_tweezer_13')
    frame_rotation_2pi(6.035714285714286, 'x_tweezer_14')
    frame_rotation_2pi(0.0, 'y_tweezer_1')
    with for_(v1,0,(v1<16),(v1+1)):
        assign(v2, 0)
        with for_(v3,0,(v3<16),(v3+1)):
            assign(a6[v3], a5[((v1*16)+v3)])
            assign(a7[v3], a1[((v1*16)+v3)])
            with if_(((a2[((v1*16)+v3)]==0)^True)):
                assign(a8[v2], a2[((v1*16)+v3)])
                assign(v2, (v2+1))
        assign(a9[0], Math.sum(a6))
        assign(a9[1], Math.sum(a7))
        assign(a9[2], 14)
        assign(v4, Math.min(a9))
        assign(v5, 0)
        with for_(v6,0,(v6<v4),(v6+1)):
            with while_(((v5<16)&(a6[v5]==0))):
                assign(v5, (v5+1))
            with if_((v5<16)):
                assign(a10[v6], a4[v5])
                assign(a11[v6], (a8[v6]-a10[v6]))
                assign(v5, (v5+1))
        align()
        with if_((v4>0)):
            assign(v10, (0.268435456*Cast.unsafe_cast_fixed(a10[0])))
            assign(v15, ((v10-0.12)<<4))
            assign(v16, 1.0)
            assign(v16, ((v16>>1)*1.9983573543419058))
            assign(v17, v15)
            assign(v17, ((v17>>5)*-1.7245840320838643))
            assign(v18, (v15*v15))
            assign(v18, ((v18>>4)*1.2846996930163719))
            assign(v19, ((v15*v15)*v15))
            assign(v19, ((v19>>4)*-1.181693255613848))
            assign(v20, (((v15*v15)*v15)*v15))
            assign(v20, ((v20>>6)*1.8576794701840778))
            assign(v21, ((((v15*v15)*v15)*v15)*v15))
            assign(v21, ((v21>>8)*-1.3380535604667327))
            assign(v22, (((((v15*v15)*v15)*v15)*v15)*v15))
            assign(v22, ((v22>>12)*1.4271361305846255))
            assign(v11, ((((((v16+v17)+v18)+v19)+v20)+v21)+v22))
            assign(v13, (v11*0.028564453125))
            assign(v14, ((v13>>12)<<12))
            update_frequency('x_tweezer_1', a10[0], 'Hz', False)
            play('rampup', 'x_tweezer_1', amplitude_scale=v11)
            with for_(v7,0.000999000999000999,(v7<0.9995004995004995),(v7+0.000999000999000999)):
                assign(v8, (v7*v7))
                assign(v9, Cast.mul_int_by_fixed(a11[0],((0.029970029970029972*v8)*((1-(2*v7))+v8))))
                assign(v10, (v10+(0.268435456*Cast.unsafe_cast_fixed(v9))))
                assign(v23, ((v10-0.12)<<4))
                assign(v24, 1.0)
                assign(v24, ((v24>>1)*1.9983573543419058))
                assign(v25, v23)
                assign(v25, ((v25>>5)*-1.7245840320838643))
                assign(v26, (v23*v23))
                assign(v26, ((v26>>4)*1.2846996930163719))
                assign(v27, ((v23*v23)*v23))
                assign(v27, ((v27>>4)*-1.181693255613848))
                assign(v28, (((v23*v23)*v23)*v23))
                assign(v28, ((v28>>6)*1.8576794701840778))
                assign(v29, ((((v23*v23)*v23)*v23)*v23))
                assign(v29, ((v29>>8)*-1.3380535604667327))
                assign(v30, (((((v23*v23)*v23)*v23)*v23)*v23))
                assign(v30, ((v30>>12)*1.4271361305846255))
                assign(v11, ((((((v24+v25)+v26)+v27)+v28)+v29)+v30))
                assign(v13, (v11*0.028564453125))
                assign(v12, ((v13-v14)*0.0015432098765432098))
                assign(v14, (((v14+Cast.mul_fixed_by_int(v12,648))>>12)<<12))
                play(ramp(v12), 'x_tweezer_1', duration=162, continue_chirp=True, chirp=(v9,None,"mHz/nsec"), timestamp_stream=r2)
            play('rampdown', 'x_tweezer_1', amplitude_scale=((v14<<5)*1.0940170940170941))
            ramp_to_zero('x_tweezer_1', 0)
            assign(v34, (0.268435456*Cast.unsafe_cast_fixed(a3[v1])))
            assign(v39, ((v34-0.10039100000000001)<<4))
            assign(v40, 1.0)
            assign(v40, ((v40>>1)*1.9983573543419058))
            assign(v41, v39)
            assign(v41, ((v41>>5)*-1.7245840320838643))
            assign(v42, (v39*v39))
            assign(v42, ((v42>>4)*1.2846996930163719))
            assign(v43, ((v39*v39)*v39))
            assign(v43, ((v43>>4)*-1.181693255613848))
            assign(v44, (((v39*v39)*v39)*v39))
            assign(v44, ((v44>>6)*1.8576794701840778))
            assign(v45, ((((v39*v39)*v39)*v39)*v39))
            assign(v45, ((v45>>8)*-1.3380535604667327))
            assign(v46, (((((v39*v39)*v39)*v39)*v39)*v39))
            assign(v46, ((v46>>12)*1.4271361305846255))
            assign(v35, ((((((v40+v41)+v42)+v43)+v44)+v45)+v46))
            assign(v37, (v35*0.028564453125))
            assign(v38, ((v37>>12)<<12))
            update_frequency('y_tweezer_1', a3[v1], 'Hz', False)
            play('rampup', 'y_tweezer_1', amplitude_scale=v35)
            with for_(v31,0.000999000999000999,(v31<0.9995004995004995),(v31+0.000999000999000999)):
                assign(v32, (v31*v31))
                assign(v33, Cast.mul_int_by_fixed(0,((0.029970029970029972*v32)*((1-(2*v31))+v32))))
                assign(v34, (v34+(0.268435456*Cast.unsafe_cast_fixed(v33))))
                assign(v47, ((v34-0.10039100000000001)<<4))
                assign(v48, 1.0)
                assign(v48, ((v48>>1)*1.9983573543419058))
                assign(v49, v47)
                assign(v49, ((v49>>5)*-1.7245840320838643))
                assign(v50, (v47*v47))
                assign(v50, ((v50>>4)*1.2846996930163719))
                assign(v51, ((v47*v47)*v47))
                assign(v51, ((v51>>4)*-1.181693255613848))
                assign(v52, (((v47*v47)*v47)*v47))
                assign(v52, ((v52>>6)*1.8576794701840778))
                assign(v53, ((((v47*v47)*v47)*v47)*v47))
                assign(v53, ((v53>>8)*-1.3380535604667327))
                assign(v54, (((((v47*v47)*v47)*v47)*v47)*v47))
                assign(v54, ((v54>>12)*1.4271361305846255))
                assign(v35, ((((((v48+v49)+v50)+v51)+v52)+v53)+v54))
                assign(v37, (v35*0.028564453125))
                assign(v36, ((v37-v38)*0.0015432098765432098))
                assign(v38, (((v38+Cast.mul_fixed_by_int(v36,648))>>12)<<12))
                play(ramp(v36), 'y_tweezer_1', duration=162, continue_chirp=True, chirp=(v33,None,"mHz/nsec"), timestamp_stream=r3)
            play('rampdown', 'y_tweezer_1', amplitude_scale=((v38<<5)*1.0940170940170941))
            ramp_to_zero('y_tweezer_1', 0)
        with if_((v4>1)):
            assign(v58, (0.268435456*Cast.unsafe_cast_fixed(a10[1])))
            assign(v63, ((v58-0.12)<<4))
            assign(v64, 1.0)
            assign(v64, ((v64>>1)*1.9983573543419058))
            assign(v65, v63)
            assign(v65, ((v65>>5)*-1.7245840320838643))
            assign(v66, (v63*v63))
            assign(v66, ((v66>>4)*1.2846996930163719))
            assign(v67, ((v63*v63)*v63))
            assign(v67, ((v67>>4)*-1.181693255613848))
            assign(v68, (((v63*v63)*v63)*v63))
            assign(v68, ((v68>>6)*1.8576794701840778))
            assign(v69, ((((v63*v63)*v63)*v63)*v63))
            assign(v69, ((v69>>8)*-1.3380535604667327))
            assign(v70, (((((v63*v63)*v63)*v63)*v63)*v63))
            assign(v70, ((v70>>12)*1.4271361305846255))
            assign(v59, ((((((v64+v65)+v66)+v67)+v68)+v69)+v70))
            assign(v61, (v59*0.028564453125))
            assign(v62, ((v61>>12)<<12))
            update_frequency('x_tweezer_2', a10[1], 'Hz', False)
            play('rampup', 'x_tweezer_2', amplitude_scale=v59)
            with for_(v55,0.000999000999000999,(v55<0.9995004995004995),(v55+0.000999000999000999)):
                assign(v56, (v55*v55))
                assign(v57, Cast.mul_int_by_fixed(a11[1],((0.029970029970029972*v56)*((1-(2*v55))+v56))))
                assign(v58, (v58+(0.268435456*Cast.unsafe_cast_fixed(v57))))
                assign(v71, ((v58-0.12)<<4))
                assign(v72, 1.0)
                assign(v72, ((v72>>1)*1.9983573543419058))
                assign(v73, v71)
                assign(v73, ((v73>>5)*-1.7245840320838643))
                assign(v74, (v71*v71))
                assign(v74, ((v74>>4)*1.2846996930163719))
                assign(v75, ((v71*v71)*v71))
                assign(v75, ((v75>>4)*-1.181693255613848))
                assign(v76, (((v71*v71)*v71)*v71))
                assign(v76, ((v76>>6)*1.8576794701840778))
                assign(v77, ((((v71*v71)*v71)*v71)*v71))
                assign(v77, ((v77>>8)*-1.3380535604667327))
                assign(v78, (((((v71*v71)*v71)*v71)*v71)*v71))
                assign(v78, ((v78>>12)*1.4271361305846255))
                assign(v59, ((((((v72+v73)+v74)+v75)+v76)+v77)+v78))
                assign(v61, (v59*0.028564453125))
                assign(v60, ((v61-v62)*0.0015432098765432098))
                assign(v62, (((v62+Cast.mul_fixed_by_int(v60,648))>>12)<<12))
                play(ramp(v60), 'x_tweezer_2', duration=162, continue_chirp=True, chirp=(v57,None,"mHz/nsec"), timestamp_stream=r4)
            play('rampdown', 'x_tweezer_2', amplitude_scale=((v62<<5)*1.0940170940170941))
            ramp_to_zero('x_tweezer_2', 0)
        with if_((v4>2)):
            assign(v82, (0.268435456*Cast.unsafe_cast_fixed(a10[2])))
            assign(v87, ((v82-0.12)<<4))
            assign(v88, 1.0)
            assign(v88, ((v88>>1)*1.9983573543419058))
            assign(v89, v87)
            assign(v89, ((v89>>5)*-1.7245840320838643))
            assign(v90, (v87*v87))
            assign(v90, ((v90>>4)*1.2846996930163719))
            assign(v91, ((v87*v87)*v87))
            assign(v91, ((v91>>4)*-1.181693255613848))
            assign(v92, (((v87*v87)*v87)*v87))
            assign(v92, ((v92>>6)*1.8576794701840778))
            assign(v93, ((((v87*v87)*v87)*v87)*v87))
            assign(v93, ((v93>>8)*-1.3380535604667327))
            assign(v94, (((((v87*v87)*v87)*v87)*v87)*v87))
            assign(v94, ((v94>>12)*1.4271361305846255))
            assign(v83, ((((((v88+v89)+v90)+v91)+v92)+v93)+v94))
            assign(v85, (v83*0.028564453125))
            assign(v86, ((v85>>12)<<12))
            update_frequency('x_tweezer_3', a10[2], 'Hz', False)
            play('rampup', 'x_tweezer_3', amplitude_scale=v83)
            with for_(v79,0.000999000999000999,(v79<0.9995004995004995),(v79+0.000999000999000999)):
                assign(v80, (v79*v79))
                assign(v81, Cast.mul_int_by_fixed(a11[2],((0.029970029970029972*v80)*((1-(2*v79))+v80))))
                assign(v82, (v82+(0.268435456*Cast.unsafe_cast_fixed(v81))))
                assign(v95, ((v82-0.12)<<4))
                assign(v96, 1.0)
                assign(v96, ((v96>>1)*1.9983573543419058))
                assign(v97, v95)
                assign(v97, ((v97>>5)*-1.7245840320838643))
                assign(v98, (v95*v95))
                assign(v98, ((v98>>4)*1.2846996930163719))
                assign(v99, ((v95*v95)*v95))
                assign(v99, ((v99>>4)*-1.181693255613848))
                assign(v100, (((v95*v95)*v95)*v95))
                assign(v100, ((v100>>6)*1.8576794701840778))
                assign(v101, ((((v95*v95)*v95)*v95)*v95))
                assign(v101, ((v101>>8)*-1.3380535604667327))
                assign(v102, (((((v95*v95)*v95)*v95)*v95)*v95))
                assign(v102, ((v102>>12)*1.4271361305846255))
                assign(v83, ((((((v96+v97)+v98)+v99)+v100)+v101)+v102))
                assign(v85, (v83*0.028564453125))
                assign(v84, ((v85-v86)*0.0015432098765432098))
                assign(v86, (((v86+Cast.mul_fixed_by_int(v84,648))>>12)<<12))
                play(ramp(v84), 'x_tweezer_3', duration=162, continue_chirp=True, chirp=(v81,None,"mHz/nsec"), timestamp_stream=r5)
            play('rampdown', 'x_tweezer_3', amplitude_scale=((v86<<5)*1.0940170940170941))
            ramp_to_zero('x_tweezer_3', 0)
        with if_((v4>3)):
            assign(v106, (0.268435456*Cast.unsafe_cast_fixed(a10[3])))
            assign(v111, ((v106-0.12)<<4))
            assign(v112, 1.0)
            assign(v112, ((v112>>1)*1.9983573543419058))
            assign(v113, v111)
            assign(v113, ((v113>>5)*-1.7245840320838643))
            assign(v114, (v111*v111))
            assign(v114, ((v114>>4)*1.2846996930163719))
            assign(v115, ((v111*v111)*v111))
            assign(v115, ((v115>>4)*-1.181693255613848))
            assign(v116, (((v111*v111)*v111)*v111))
            assign(v116, ((v116>>6)*1.8576794701840778))
            assign(v117, ((((v111*v111)*v111)*v111)*v111))
            assign(v117, ((v117>>8)*-1.3380535604667327))
            assign(v118, (((((v111*v111)*v111)*v111)*v111)*v111))
            assign(v118, ((v118>>12)*1.4271361305846255))
            assign(v107, ((((((v112+v113)+v114)+v115)+v116)+v117)+v118))
            assign(v109, (v107*0.028564453125))
            assign(v110, ((v109>>12)<<12))
            update_frequency('x_tweezer_4', a10[3], 'Hz', False)
            play('rampup', 'x_tweezer_4', amplitude_scale=v107)
            with for_(v103,0.000999000999000999,(v103<0.9995004995004995),(v103+0.000999000999000999)):
                assign(v104, (v103*v103))
                assign(v105, Cast.mul_int_by_fixed(a11[3],((0.029970029970029972*v104)*((1-(2*v103))+v104))))
                assign(v106, (v106+(0.268435456*Cast.unsafe_cast_fixed(v105))))
                assign(v119, ((v106-0.12)<<4))
                assign(v120, 1.0)
                assign(v120, ((v120>>1)*1.9983573543419058))
                assign(v121, v119)
                assign(v121, ((v121>>5)*-1.7245840320838643))
                assign(v122, (v119*v119))
                assign(v122, ((v122>>4)*1.2846996930163719))
                assign(v123, ((v119*v119)*v119))
                assign(v123, ((v123>>4)*-1.181693255613848))
                assign(v124, (((v119*v119)*v119)*v119))
                assign(v124, ((v124>>6)*1.8576794701840778))
                assign(v125, ((((v119*v119)*v119)*v119)*v119))
                assign(v125, ((v125>>8)*-1.3380535604667327))
                assign(v126, (((((v119*v119)*v119)*v119)*v119)*v119))
                assign(v126, ((v126>>12)*1.4271361305846255))
                assign(v107, ((((((v120+v121)+v122)+v123)+v124)+v125)+v126))
                assign(v109, (v107*0.028564453125))
                assign(v108, ((v109-v110)*0.0015432098765432098))
                assign(v110, (((v110+Cast.mul_fixed_by_int(v108,648))>>12)<<12))
                play(ramp(v108), 'x_tweezer_4', duration=162, continue_chirp=True, chirp=(v105,None,"mHz/nsec"), timestamp_stream=r6)
            play('rampdown', 'x_tweezer_4', amplitude_scale=((v110<<5)*1.0940170940170941))
            ramp_to_zero('x_tweezer_4', 0)
        with if_((v4>4)):
            assign(v130, (0.268435456*Cast.unsafe_cast_fixed(a10[4])))
            assign(v135, ((v130-0.12)<<4))
            assign(v136, 1.0)
            assign(v136, ((v136>>1)*1.9983573543419058))
            assign(v137, v135)
            assign(v137, ((v137>>5)*-1.7245840320838643))
            assign(v138, (v135*v135))
            assign(v138, ((v138>>4)*1.2846996930163719))
            assign(v139, ((v135*v135)*v135))
            assign(v139, ((v139>>4)*-1.181693255613848))
            assign(v140, (((v135*v135)*v135)*v135))
            assign(v140, ((v140>>6)*1.8576794701840778))
            assign(v141, ((((v135*v135)*v135)*v135)*v135))
            assign(v141, ((v141>>8)*-1.3380535604667327))
            assign(v142, (((((v135*v135)*v135)*v135)*v135)*v135))
            assign(v142, ((v142>>12)*1.4271361305846255))
            assign(v131, ((((((v136+v137)+v138)+v139)+v140)+v141)+v142))
            assign(v133, (v131*0.028564453125))
            assign(v134, ((v133>>12)<<12))
            update_frequency('x_tweezer_5', a10[4], 'Hz', False)
            play('rampup', 'x_tweezer_5', amplitude_scale=v131)
            with for_(v127,0.000999000999000999,(v127<0.9995004995004995),(v127+0.000999000999000999)):
                assign(v128, (v127*v127))
                assign(v129, Cast.mul_int_by_fixed(a11[4],((0.029970029970029972*v128)*((1-(2*v127))+v128))))
                assign(v130, (v130+(0.268435456*Cast.unsafe_cast_fixed(v129))))
                assign(v143, ((v130-0.12)<<4))
                assign(v144, 1.0)
                assign(v144, ((v144>>1)*1.9983573543419058))
                assign(v145, v143)
                assign(v145, ((v145>>5)*-1.7245840320838643))
                assign(v146, (v143*v143))
                assign(v146, ((v146>>4)*1.2846996930163719))
                assign(v147, ((v143*v143)*v143))
                assign(v147, ((v147>>4)*-1.181693255613848))
                assign(v148, (((v143*v143)*v143)*v143))
                assign(v148, ((v148>>6)*1.8576794701840778))
                assign(v149, ((((v143*v143)*v143)*v143)*v143))
                assign(v149, ((v149>>8)*-1.3380535604667327))
                assign(v150, (((((v143*v143)*v143)*v143)*v143)*v143))
                assign(v150, ((v150>>12)*1.4271361305846255))
                assign(v131, ((((((v144+v145)+v146)+v147)+v148)+v149)+v150))
                assign(v133, (v131*0.028564453125))
                assign(v132, ((v133-v134)*0.0015432098765432098))
                assign(v134, (((v134+Cast.mul_fixed_by_int(v132,648))>>12)<<12))
                play(ramp(v132), 'x_tweezer_5', duration=162, continue_chirp=True, chirp=(v129,None,"mHz/nsec"), timestamp_stream=r7)
            play('rampdown', 'x_tweezer_5', amplitude_scale=((v134<<5)*1.0940170940170941))
            ramp_to_zero('x_tweezer_5', 0)
        with if_((v4>5)):
            assign(v154, (0.268435456*Cast.unsafe_cast_fixed(a10[5])))
            assign(v159, ((v154-0.12)<<4))
            assign(v160, 1.0)
            assign(v160, ((v160>>1)*1.9983573543419058))
            assign(v161, v159)
            assign(v161, ((v161>>5)*-1.7245840320838643))
            assign(v162, (v159*v159))
            assign(v162, ((v162>>4)*1.2846996930163719))
            assign(v163, ((v159*v159)*v159))
            assign(v163, ((v163>>4)*-1.181693255613848))
            assign(v164, (((v159*v159)*v159)*v159))
            assign(v164, ((v164>>6)*1.8576794701840778))
            assign(v165, ((((v159*v159)*v159)*v159)*v159))
            assign(v165, ((v165>>8)*-1.3380535604667327))
            assign(v166, (((((v159*v159)*v159)*v159)*v159)*v159))
            assign(v166, ((v166>>12)*1.4271361305846255))
            assign(v155, ((((((v160+v161)+v162)+v163)+v164)+v165)+v166))
            assign(v157, (v155*0.028564453125))
            assign(v158, ((v157>>12)<<12))
            update_frequency('x_tweezer_6', a10[5], 'Hz', False)
            play('rampup', 'x_tweezer_6', amplitude_scale=v155)
            with for_(v151,0.000999000999000999,(v151<0.9995004995004995),(v151+0.000999000999000999)):
                assign(v152, (v151*v151))
                assign(v153, Cast.mul_int_by_fixed(a11[5],((0.029970029970029972*v152)*((1-(2*v151))+v152))))
                assign(v154, (v154+(0.268435456*Cast.unsafe_cast_fixed(v153))))
                assign(v167, ((v154-0.12)<<4))
                assign(v168, 1.0)
                assign(v168, ((v168>>1)*1.9983573543419058))
                assign(v169, v167)
                assign(v169, ((v169>>5)*-1.7245840320838643))
                assign(v170, (v167*v167))
                assign(v170, ((v170>>4)*1.2846996930163719))
                assign(v171, ((v167*v167)*v167))
                assign(v171, ((v171>>4)*-1.181693255613848))
                assign(v172, (((v167*v167)*v167)*v167))
                assign(v172, ((v172>>6)*1.8576794701840778))
                assign(v173, ((((v167*v167)*v167)*v167)*v167))
                assign(v173, ((v173>>8)*-1.3380535604667327))
                assign(v174, (((((v167*v167)*v167)*v167)*v167)*v167))
                assign(v174, ((v174>>12)*1.4271361305846255))
                assign(v155, ((((((v168+v169)+v170)+v171)+v172)+v173)+v174))
                assign(v157, (v155*0.028564453125))
                assign(v156, ((v157-v158)*0.0015432098765432098))
                assign(v158, (((v158+Cast.mul_fixed_by_int(v156,648))>>12)<<12))
                play(ramp(v156), 'x_tweezer_6', duration=162, continue_chirp=True, chirp=(v153,None,"mHz/nsec"), timestamp_stream=r8)
            play('rampdown', 'x_tweezer_6', amplitude_scale=((v158<<5)*1.0940170940170941))
            ramp_to_zero('x_tweezer_6', 0)
        with if_((v4>6)):
            assign(v178, (0.268435456*Cast.unsafe_cast_fixed(a10[6])))
            assign(v183, ((v178-0.12)<<4))
            assign(v184, 1.0)
            assign(v184, ((v184>>1)*1.9983573543419058))
            assign(v185, v183)
            assign(v185, ((v185>>5)*-1.7245840320838643))
            assign(v186, (v183*v183))
            assign(v186, ((v186>>4)*1.2846996930163719))
            assign(v187, ((v183*v183)*v183))
            assign(v187, ((v187>>4)*-1.181693255613848))
            assign(v188, (((v183*v183)*v183)*v183))
            assign(v188, ((v188>>6)*1.8576794701840778))
            assign(v189, ((((v183*v183)*v183)*v183)*v183))
            assign(v189, ((v189>>8)*-1.3380535604667327))
            assign(v190, (((((v183*v183)*v183)*v183)*v183)*v183))
            assign(v190, ((v190>>12)*1.4271361305846255))
            assign(v179, ((((((v184+v185)+v186)+v187)+v188)+v189)+v190))
            assign(v181, (v179*0.028564453125))
            assign(v182, ((v181>>12)<<12))
            update_frequency('x_tweezer_7', a10[6], 'Hz', False)
            play('rampup', 'x_tweezer_7', amplitude_scale=v179)
            with for_(v175,0.000999000999000999,(v175<0.9995004995004995),(v175+0.000999000999000999)):
                assign(v176, (v175*v175))
                assign(v177, Cast.mul_int_by_fixed(a11[6],((0.029970029970029972*v176)*((1-(2*v175))+v176))))
                assign(v178, (v178+(0.268435456*Cast.unsafe_cast_fixed(v177))))
                assign(v191, ((v178-0.12)<<4))
                assign(v192, 1.0)
                assign(v192, ((v192>>1)*1.9983573543419058))
                assign(v193, v191)
                assign(v193, ((v193>>5)*-1.7245840320838643))
                assign(v194, (v191*v191))
                assign(v194, ((v194>>4)*1.2846996930163719))
                assign(v195, ((v191*v191)*v191))
                assign(v195, ((v195>>4)*-1.181693255613848))
                assign(v196, (((v191*v191)*v191)*v191))
                assign(v196, ((v196>>6)*1.8576794701840778))
                assign(v197, ((((v191*v191)*v191)*v191)*v191))
                assign(v197, ((v197>>8)*-1.3380535604667327))
                assign(v198, (((((v191*v191)*v191)*v191)*v191)*v191))
                assign(v198, ((v198>>12)*1.4271361305846255))
                assign(v179, ((((((v192+v193)+v194)+v195)+v196)+v197)+v198))
                assign(v181, (v179*0.028564453125))
                assign(v180, ((v181-v182)*0.0015432098765432098))
                assign(v182, (((v182+Cast.mul_fixed_by_int(v180,648))>>12)<<12))
                play(ramp(v180), 'x_tweezer_7', duration=162, continue_chirp=True, chirp=(v177,None,"mHz/nsec"), timestamp_stream=r9)
            play('rampdown', 'x_tweezer_7', amplitude_scale=((v182<<5)*1.0940170940170941))
            ramp_to_zero('x_tweezer_7', 0)
        with if_((v4>7)):
            assign(v202, (0.268435456*Cast.unsafe_cast_fixed(a10[7])))
            assign(v207, ((v202-0.12)<<4))
            assign(v208, 1.0)
            assign(v208, ((v208>>1)*1.9983573543419058))
            assign(v209, v207)
            assign(v209, ((v209>>5)*-1.7245840320838643))
            assign(v210, (v207*v207))
            assign(v210, ((v210>>4)*1.2846996930163719))
            assign(v211, ((v207*v207)*v207))
            assign(v211, ((v211>>4)*-1.181693255613848))
            assign(v212, (((v207*v207)*v207)*v207))
            assign(v212, ((v212>>6)*1.8576794701840778))
            assign(v213, ((((v207*v207)*v207)*v207)*v207))
            assign(v213, ((v213>>8)*-1.3380535604667327))
            assign(v214, (((((v207*v207)*v207)*v207)*v207)*v207))
            assign(v214, ((v214>>12)*1.4271361305846255))
            assign(v203, ((((((v208+v209)+v210)+v211)+v212)+v213)+v214))
            assign(v205, (v203*0.028564453125))
            assign(v206, ((v205>>12)<<12))
            update_frequency('x_tweezer_8', a10[7], 'Hz', False)
            play('rampup', 'x_tweezer_8', amplitude_scale=v203)
            with for_(v199,0.000999000999000999,(v199<0.9995004995004995),(v199+0.000999000999000999)):
                assign(v200, (v199*v199))
                assign(v201, Cast.mul_int_by_fixed(a11[7],((0.029970029970029972*v200)*((1-(2*v199))+v200))))
                assign(v202, (v202+(0.268435456*Cast.unsafe_cast_fixed(v201))))
                assign(v215, ((v202-0.12)<<4))
                assign(v216, 1.0)
                assign(v216, ((v216>>1)*1.9983573543419058))
                assign(v217, v215)
                assign(v217, ((v217>>5)*-1.7245840320838643))
                assign(v218, (v215*v215))
                assign(v218, ((v218>>4)*1.2846996930163719))
                assign(v219, ((v215*v215)*v215))
                assign(v219, ((v219>>4)*-1.181693255613848))
                assign(v220, (((v215*v215)*v215)*v215))
                assign(v220, ((v220>>6)*1.8576794701840778))
                assign(v221, ((((v215*v215)*v215)*v215)*v215))
                assign(v221, ((v221>>8)*-1.3380535604667327))
                assign(v222, (((((v215*v215)*v215)*v215)*v215)*v215))
                assign(v222, ((v222>>12)*1.4271361305846255))
                assign(v203, ((((((v216+v217)+v218)+v219)+v220)+v221)+v222))
                assign(v205, (v203*0.028564453125))
                assign(v204, ((v205-v206)*0.0015432098765432098))
                assign(v206, (((v206+Cast.mul_fixed_by_int(v204,648))>>12)<<12))
                play(ramp(v204), 'x_tweezer_8', duration=162, continue_chirp=True, chirp=(v201,None,"mHz/nsec"), timestamp_stream=r10)
            play('rampdown', 'x_tweezer_8', amplitude_scale=((v206<<5)*1.0940170940170941))
            ramp_to_zero('x_tweezer_8', 0)
        with if_((v4>8)):
            assign(v226, (0.268435456*Cast.unsafe_cast_fixed(a10[8])))
            assign(v231, ((v226-0.12)<<4))
            assign(v232, 1.0)
            assign(v232, ((v232>>1)*1.9983573543419058))
            assign(v233, v231)
            assign(v233, ((v233>>5)*-1.7245840320838643))
            assign(v234, (v231*v231))
            assign(v234, ((v234>>4)*1.2846996930163719))
            assign(v235, ((v231*v231)*v231))
            assign(v235, ((v235>>4)*-1.181693255613848))
            assign(v236, (((v231*v231)*v231)*v231))
            assign(v236, ((v236>>6)*1.8576794701840778))
            assign(v237, ((((v231*v231)*v231)*v231)*v231))
            assign(v237, ((v237>>8)*-1.3380535604667327))
            assign(v238, (((((v231*v231)*v231)*v231)*v231)*v231))
            assign(v238, ((v238>>12)*1.4271361305846255))
            assign(v227, ((((((v232+v233)+v234)+v235)+v236)+v237)+v238))
            assign(v229, (v227*0.028564453125))
            assign(v230, ((v229>>12)<<12))
            update_frequency('x_tweezer_9', a10[8], 'Hz', False)
            play('rampup', 'x_tweezer_9', amplitude_scale=v227)
            with for_(v223,0.000999000999000999,(v223<0.9995004995004995),(v223+0.000999000999000999)):
                assign(v224, (v223*v223))
                assign(v225, Cast.mul_int_by_fixed(a11[8],((0.029970029970029972*v224)*((1-(2*v223))+v224))))
                assign(v226, (v226+(0.268435456*Cast.unsafe_cast_fixed(v225))))
                assign(v239, ((v226-0.12)<<4))
                assign(v240, 1.0)
                assign(v240, ((v240>>1)*1.9983573543419058))
                assign(v241, v239)
                assign(v241, ((v241>>5)*-1.7245840320838643))
                assign(v242, (v239*v239))
                assign(v242, ((v242>>4)*1.2846996930163719))
                assign(v243, ((v239*v239)*v239))
                assign(v243, ((v243>>4)*-1.181693255613848))
                assign(v244, (((v239*v239)*v239)*v239))
                assign(v244, ((v244>>6)*1.8576794701840778))
                assign(v245, ((((v239*v239)*v239)*v239)*v239))
                assign(v245, ((v245>>8)*-1.3380535604667327))
                assign(v246, (((((v239*v239)*v239)*v239)*v239)*v239))
                assign(v246, ((v246>>12)*1.4271361305846255))
                assign(v227, ((((((v240+v241)+v242)+v243)+v244)+v245)+v246))
                assign(v229, (v227*0.028564453125))
                assign(v228, ((v229-v230)*0.0015432098765432098))
                assign(v230, (((v230+Cast.mul_fixed_by_int(v228,648))>>12)<<12))
                play(ramp(v228), 'x_tweezer_9', duration=162, continue_chirp=True, chirp=(v225,None,"mHz/nsec"), timestamp_stream=r11)
            play('rampdown', 'x_tweezer_9', amplitude_scale=((v230<<5)*1.0940170940170941))
            ramp_to_zero('x_tweezer_9', 0)
        with if_((v4>9)):
            assign(v250, (0.268435456*Cast.unsafe_cast_fixed(a10[9])))
            assign(v255, ((v250-0.12)<<4))
            assign(v256, 1.0)
            assign(v256, ((v256>>1)*1.9983573543419058))
            assign(v257, v255)
            assign(v257, ((v257>>5)*-1.7245840320838643))
            assign(v258, (v255*v255))
            assign(v258, ((v258>>4)*1.2846996930163719))
            assign(v259, ((v255*v255)*v255))
            assign(v259, ((v259>>4)*-1.181693255613848))
            assign(v260, (((v255*v255)*v255)*v255))
            assign(v260, ((v260>>6)*1.8576794701840778))
            assign(v261, ((((v255*v255)*v255)*v255)*v255))
            assign(v261, ((v261>>8)*-1.3380535604667327))
            assign(v262, (((((v255*v255)*v255)*v255)*v255)*v255))
            assign(v262, ((v262>>12)*1.4271361305846255))
            assign(v251, ((((((v256+v257)+v258)+v259)+v260)+v261)+v262))
            assign(v253, (v251*0.028564453125))
            assign(v254, ((v253>>12)<<12))
            update_frequency('x_tweezer_10', a10[9], 'Hz', False)
            play('rampup', 'x_tweezer_10', amplitude_scale=v251)
            with for_(v247,0.000999000999000999,(v247<0.9995004995004995),(v247+0.000999000999000999)):
                assign(v248, (v247*v247))
                assign(v249, Cast.mul_int_by_fixed(a11[9],((0.029970029970029972*v248)*((1-(2*v247))+v248))))
                assign(v250, (v250+(0.268435456*Cast.unsafe_cast_fixed(v249))))
                assign(v263, ((v250-0.12)<<4))
                assign(v264, 1.0)
                assign(v264, ((v264>>1)*1.9983573543419058))
                assign(v265, v263)
                assign(v265, ((v265>>5)*-1.7245840320838643))
                assign(v266, (v263*v263))
                assign(v266, ((v266>>4)*1.2846996930163719))
                assign(v267, ((v263*v263)*v263))
                assign(v267, ((v267>>4)*-1.181693255613848))
                assign(v268, (((v263*v263)*v263)*v263))
                assign(v268, ((v268>>6)*1.8576794701840778))
                assign(v269, ((((v263*v263)*v263)*v263)*v263))
                assign(v269, ((v269>>8)*-1.3380535604667327))
                assign(v270, (((((v263*v263)*v263)*v263)*v263)*v263))
                assign(v270, ((v270>>12)*1.4271361305846255))
                assign(v251, ((((((v264+v265)+v266)+v267)+v268)+v269)+v270))
                assign(v253, (v251*0.028564453125))
                assign(v252, ((v253-v254)*0.0015432098765432098))
                assign(v254, (((v254+Cast.mul_fixed_by_int(v252,648))>>12)<<12))
                play(ramp(v252), 'x_tweezer_10', duration=162, continue_chirp=True, chirp=(v249,None,"mHz/nsec"), timestamp_stream=r12)
            play('rampdown', 'x_tweezer_10', amplitude_scale=((v254<<5)*1.0940170940170941))
            ramp_to_zero('x_tweezer_10', 0)
        with if_((v4>10)):
            assign(v274, (0.268435456*Cast.unsafe_cast_fixed(a10[10])))
            assign(v279, ((v274-0.12)<<4))
            assign(v280, 1.0)
            assign(v280, ((v280>>1)*1.9983573543419058))
            assign(v281, v279)
            assign(v281, ((v281>>5)*-1.7245840320838643))
            assign(v282, (v279*v279))
            assign(v282, ((v282>>4)*1.2846996930163719))
            assign(v283, ((v279*v279)*v279))
            assign(v283, ((v283>>4)*-1.181693255613848))
            assign(v284, (((v279*v279)*v279)*v279))
            assign(v284, ((v284>>6)*1.8576794701840778))
            assign(v285, ((((v279*v279)*v279)*v279)*v279))
            assign(v285, ((v285>>8)*-1.3380535604667327))
            assign(v286, (((((v279*v279)*v279)*v279)*v279)*v279))
            assign(v286, ((v286>>12)*1.4271361305846255))
            assign(v275, ((((((v280+v281)+v282)+v283)+v284)+v285)+v286))
            assign(v277, (v275*0.028564453125))
            assign(v278, ((v277>>12)<<12))
            update_frequency('x_tweezer_11', a10[10], 'Hz', False)
            play('rampup', 'x_tweezer_11', amplitude_scale=v275)
            with for_(v271,0.000999000999000999,(v271<0.9995004995004995),(v271+0.000999000999000999)):
                assign(v272, (v271*v271))
                assign(v273, Cast.mul_int_by_fixed(a11[10],((0.029970029970029972*v272)*((1-(2*v271))+v272))))
                assign(v274, (v274+(0.268435456*Cast.unsafe_cast_fixed(v273))))
                assign(v287, ((v274-0.12)<<4))
                assign(v288, 1.0)
                assign(v288, ((v288>>1)*1.9983573543419058))
                assign(v289, v287)
                assign(v289, ((v289>>5)*-1.7245840320838643))
                assign(v290, (v287*v287))
                assign(v290, ((v290>>4)*1.2846996930163719))
                assign(v291, ((v287*v287)*v287))
                assign(v291, ((v291>>4)*-1.181693255613848))
                assign(v292, (((v287*v287)*v287)*v287))
                assign(v292, ((v292>>6)*1.8576794701840778))
                assign(v293, ((((v287*v287)*v287)*v287)*v287))
                assign(v293, ((v293>>8)*-1.3380535604667327))
                assign(v294, (((((v287*v287)*v287)*v287)*v287)*v287))
                assign(v294, ((v294>>12)*1.4271361305846255))
                assign(v275, ((((((v288+v289)+v290)+v291)+v292)+v293)+v294))
                assign(v277, (v275*0.028564453125))
                assign(v276, ((v277-v278)*0.0015432098765432098))
                assign(v278, (((v278+Cast.mul_fixed_by_int(v276,648))>>12)<<12))
                play(ramp(v276), 'x_tweezer_11', duration=162, continue_chirp=True, chirp=(v273,None,"mHz/nsec"), timestamp_stream=r13)
            play('rampdown', 'x_tweezer_11', amplitude_scale=((v278<<5)*1.0940170940170941))
            ramp_to_zero('x_tweezer_11', 0)
        with if_((v4>11)):
            assign(v298, (0.268435456*Cast.unsafe_cast_fixed(a10[11])))
            assign(v303, ((v298-0.12)<<4))
            assign(v304, 1.0)
            assign(v304, ((v304>>1)*1.9983573543419058))
            assign(v305, v303)
            assign(v305, ((v305>>5)*-1.7245840320838643))
            assign(v306, (v303*v303))
            assign(v306, ((v306>>4)*1.2846996930163719))
            assign(v307, ((v303*v303)*v303))
            assign(v307, ((v307>>4)*-1.181693255613848))
            assign(v308, (((v303*v303)*v303)*v303))
            assign(v308, ((v308>>6)*1.8576794701840778))
            assign(v309, ((((v303*v303)*v303)*v303)*v303))
            assign(v309, ((v309>>8)*-1.3380535604667327))
            assign(v310, (((((v303*v303)*v303)*v303)*v303)*v303))
            assign(v310, ((v310>>12)*1.4271361305846255))
            assign(v299, ((((((v304+v305)+v306)+v307)+v308)+v309)+v310))
            assign(v301, (v299*0.028564453125))
            assign(v302, ((v301>>12)<<12))
            update_frequency('x_tweezer_12', a10[11], 'Hz', False)
            play('rampup', 'x_tweezer_12', amplitude_scale=v299)
            with for_(v295,0.000999000999000999,(v295<0.9995004995004995),(v295+0.000999000999000999)):
                assign(v296, (v295*v295))
                assign(v297, Cast.mul_int_by_fixed(a11[11],((0.029970029970029972*v296)*((1-(2*v295))+v296))))
                assign(v298, (v298+(0.268435456*Cast.unsafe_cast_fixed(v297))))
                assign(v311, ((v298-0.12)<<4))
                assign(v312, 1.0)
                assign(v312, ((v312>>1)*1.9983573543419058))
                assign(v313, v311)
                assign(v313, ((v313>>5)*-1.7245840320838643))
                assign(v314, (v311*v311))
                assign(v314, ((v314>>4)*1.2846996930163719))
                assign(v315, ((v311*v311)*v311))
                assign(v315, ((v315>>4)*-1.181693255613848))
                assign(v316, (((v311*v311)*v311)*v311))
                assign(v316, ((v316>>6)*1.8576794701840778))
                assign(v317, ((((v311*v311)*v311)*v311)*v311))
                assign(v317, ((v317>>8)*-1.3380535604667327))
                assign(v318, (((((v311*v311)*v311)*v311)*v311)*v311))
                assign(v318, ((v318>>12)*1.4271361305846255))
                assign(v299, ((((((v312+v313)+v314)+v315)+v316)+v317)+v318))
                assign(v301, (v299*0.028564453125))
                assign(v300, ((v301-v302)*0.0015432098765432098))
                assign(v302, (((v302+Cast.mul_fixed_by_int(v300,648))>>12)<<12))
                play(ramp(v300), 'x_tweezer_12', duration=162, continue_chirp=True, chirp=(v297,None,"mHz/nsec"), timestamp_stream=r14)
            play('rampdown', 'x_tweezer_12', amplitude_scale=((v302<<5)*1.0940170940170941))
            ramp_to_zero('x_tweezer_12', 0)
        with if_((v4>12)):
            assign(v322, (0.268435456*Cast.unsafe_cast_fixed(a10[12])))
            assign(v327, ((v322-0.12)<<4))
            assign(v328, 1.0)
            assign(v328, ((v328>>1)*1.9983573543419058))
            assign(v329, v327)
            assign(v329, ((v329>>5)*-1.7245840320838643))
            assign(v330, (v327*v327))
            assign(v330, ((v330>>4)*1.2846996930163719))
            assign(v331, ((v327*v327)*v327))
            assign(v331, ((v331>>4)*-1.181693255613848))
            assign(v332, (((v327*v327)*v327)*v327))
            assign(v332, ((v332>>6)*1.8576794701840778))
            assign(v333, ((((v327*v327)*v327)*v327)*v327))
            assign(v333, ((v333>>8)*-1.3380535604667327))
            assign(v334, (((((v327*v327)*v327)*v327)*v327)*v327))
            assign(v334, ((v334>>12)*1.4271361305846255))
            assign(v323, ((((((v328+v329)+v330)+v331)+v332)+v333)+v334))
            assign(v325, (v323*0.028564453125))
            assign(v326, ((v325>>12)<<12))
            update_frequency('x_tweezer_13', a10[12], 'Hz', False)
            play('rampup', 'x_tweezer_13', amplitude_scale=v323)
            with for_(v319,0.000999000999000999,(v319<0.9995004995004995),(v319+0.000999000999000999)):
                assign(v320, (v319*v319))
                assign(v321, Cast.mul_int_by_fixed(a11[12],((0.029970029970029972*v320)*((1-(2*v319))+v320))))
                assign(v322, (v322+(0.268435456*Cast.unsafe_cast_fixed(v321))))
                assign(v335, ((v322-0.12)<<4))
                assign(v336, 1.0)
                assign(v336, ((v336>>1)*1.9983573543419058))
                assign(v337, v335)
                assign(v337, ((v337>>5)*-1.7245840320838643))
                assign(v338, (v335*v335))
                assign(v338, ((v338>>4)*1.2846996930163719))
                assign(v339, ((v335*v335)*v335))
                assign(v339, ((v339>>4)*-1.181693255613848))
                assign(v340, (((v335*v335)*v335)*v335))
                assign(v340, ((v340>>6)*1.8576794701840778))
                assign(v341, ((((v335*v335)*v335)*v335)*v335))
                assign(v341, ((v341>>8)*-1.3380535604667327))
                assign(v342, (((((v335*v335)*v335)*v335)*v335)*v335))
                assign(v342, ((v342>>12)*1.4271361305846255))
                assign(v323, ((((((v336+v337)+v338)+v339)+v340)+v341)+v342))
                assign(v325, (v323*0.028564453125))
                assign(v324, ((v325-v326)*0.0015432098765432098))
                assign(v326, (((v326+Cast.mul_fixed_by_int(v324,648))>>12)<<12))
                play(ramp(v324), 'x_tweezer_13', duration=162, continue_chirp=True, chirp=(v321,None,"mHz/nsec"), timestamp_stream=r15)
            play('rampdown', 'x_tweezer_13', amplitude_scale=((v326<<5)*1.0940170940170941))
            ramp_to_zero('x_tweezer_13', 0)
        with if_((v4>13)):
            assign(v346, (0.268435456*Cast.unsafe_cast_fixed(a10[13])))
            assign(v351, ((v346-0.12)<<4))
            assign(v352, 1.0)
            assign(v352, ((v352>>1)*1.9983573543419058))
            assign(v353, v351)
            assign(v353, ((v353>>5)*-1.7245840320838643))
            assign(v354, (v351*v351))
            assign(v354, ((v354>>4)*1.2846996930163719))
            assign(v355, ((v351*v351)*v351))
            assign(v355, ((v355>>4)*-1.181693255613848))
            assign(v356, (((v351*v351)*v351)*v351))
            assign(v356, ((v356>>6)*1.8576794701840778))
            assign(v357, ((((v351*v351)*v351)*v351)*v351))
            assign(v357, ((v357>>8)*-1.3380535604667327))
            assign(v358, (((((v351*v351)*v351)*v351)*v351)*v351))
            assign(v358, ((v358>>12)*1.4271361305846255))
            assign(v347, ((((((v352+v353)+v354)+v355)+v356)+v357)+v358))
            assign(v349, (v347*0.028564453125))
            assign(v350, ((v349>>12)<<12))
            update_frequency('x_tweezer_14', a10[13], 'Hz', False)
            play('rampup', 'x_tweezer_14', amplitude_scale=v347)
            with for_(v343,0.000999000999000999,(v343<0.9995004995004995),(v343+0.000999000999000999)):
                assign(v344, (v343*v343))
                assign(v345, Cast.mul_int_by_fixed(a11[13],((0.029970029970029972*v344)*((1-(2*v343))+v344))))
                assign(v346, (v346+(0.268435456*Cast.unsafe_cast_fixed(v345))))
                assign(v359, ((v346-0.12)<<4))
                assign(v360, 1.0)
                assign(v360, ((v360>>1)*1.9983573543419058))
                assign(v361, v359)
                assign(v361, ((v361>>5)*-1.7245840320838643))
                assign(v362, (v359*v359))
                assign(v362, ((v362>>4)*1.2846996930163719))
                assign(v363, ((v359*v359)*v359))
                assign(v363, ((v363>>4)*-1.181693255613848))
                assign(v364, (((v359*v359)*v359)*v359))
                assign(v364, ((v364>>6)*1.8576794701840778))
                assign(v365, ((((v359*v359)*v359)*v359)*v359))
                assign(v365, ((v365>>8)*-1.3380535604667327))
                assign(v366, (((((v359*v359)*v359)*v359)*v359)*v359))
                assign(v366, ((v366>>12)*1.4271361305846255))
                assign(v347, ((((((v360+v361)+v362)+v363)+v364)+v365)+v366))
                assign(v349, (v347*0.028564453125))
                assign(v348, ((v349-v350)*0.0015432098765432098))
                assign(v350, (((v350+Cast.mul_fixed_by_int(v348,648))>>12)<<12))
                play(ramp(v348), 'x_tweezer_14', duration=162, continue_chirp=True, chirp=(v345,None,"mHz/nsec"), timestamp_stream=r16)
            play('rampdown', 'x_tweezer_14', amplitude_scale=((v350<<5)*1.0940170940170941))
            ramp_to_zero('x_tweezer_14', 0)
        measure('readout', 'detector', adc_stream=atr_r1)
        align('x_tweezer_1', 'x_tweezer_2', 'x_tweezer_3', 'x_tweezer_4', 'x_tweezer_5', 'x_tweezer_6', 'x_tweezer_7', 'x_tweezer_8', 'x_tweezer_9', 'x_tweezer_10', 'x_tweezer_11', 'x_tweezer_12', 'x_tweezer_13', 'x_tweezer_14', 'y_tweezer_1', 'detector')
    with stream_processing():
        r2.save_all("t_x_tweezer_1")
        r3.save_all("t_y_tweezer_1")
        r4.save_all("t_x_tweezer_2")
        r5.save_all("t_x_tweezer_3")
        r6.save_all("t_x_tweezer_4")
        r7.save_all("t_x_tweezer_5")
        r8.save_all("t_x_tweezer_6")
        r9.save_all("t_x_tweezer_7")
        r10.save_all("t_x_tweezer_8")
        r11.save_all("t_x_tweezer_9")
        r12.save_all("t_x_tweezer_10")
        r13.save_all("t_x_tweezer_11")
        r14.save_all("t_x_tweezer_12")
        r15.save_all("t_x_tweezer_13")
        r16.save_all("t_x_tweezer_14")
        atr_r1.input1().save_all("raw_data")

config = {
    "controllers": {
        "con1": {
            "type": "opx1000",
            "fems": {
                "5": {
                    "type": "LF",
                    "analog_outputs": {
                        "7": {
                            "offset": 0.0,
                            "sampling_rate": 1000000000.0,
                            "output_mode": "direct",
                            "upsampling_mode": "mw",
                        },
                        "8": {
                            "offset": 0.0,
                            "sampling_rate": 1000000000.0,
                            "output_mode": "direct",
                            "upsampling_mode": "mw",
                        },
                    },
                    "analog_inputs": {
                        "1": {
                            "offset": 0.0,
                            "sampling_rate": 1000000000.0,
                        },
                    },
                },
            },
        },
    },
    "elements": {
        "x_tweezer_1": {
            "singleInput": {
                "port": ('con1', 5, 7),
            },
            "intermediate_frequency": 80000000,
            "operations": {
                "hold": "zero_pulse",
                "const": "const_pulse",
                "rampup": "rampup_pulse",
                "rampdown": "rampdown_pulse",
            },
            "sticky": {
                "analog": True,
            },
            "core": "x_tweezer_1",
        },
        "x_tweezer_2": {
            "singleInput": {
                "port": ('con1', 5, 7),
            },
            "intermediate_frequency": 83076923,
            "operations": {
                "hold": "zero_pulse",
                "const": "const_pulse",
                "rampup": "rampup_pulse",
                "rampdown": "rampdown_pulse",
            },
            "sticky": {
                "analog": True,
            },
            "core": "x_tweezer_2",
        },
        "x_tweezer_3": {
            "singleInput": {
                "port": ('con1', 5, 7),
            },
            "intermediate_frequency": 86153846,
            "operations": {
                "hold": "zero_pulse",
                "const": "const_pulse",
                "rampup": "rampup_pulse",
                "rampdown": "rampdown_pulse",
            },
            "sticky": {
                "analog": True,
            },
            "core": "x_tweezer_3",
        },
        "x_tweezer_4": {
            "singleInput": {
                "port": ('con1', 5, 7),
            },
            "intermediate_frequency": 89230769,
            "operations": {
                "hold": "zero_pulse",
                "const": "const_pulse",
                "rampup": "rampup_pulse",
                "rampdown": "rampdown_pulse",
            },
            "sticky": {
                "analog": True,
            },
            "core": "x_tweezer_4",
        },
        "x_tweezer_5": {
            "singleInput": {
                "port": ('con1', 5, 7),
            },
            "intermediate_frequency": 92307692,
            "operations": {
                "hold": "zero_pulse",
                "const": "const_pulse",
                "rampup": "rampup_pulse",
                "rampdown": "rampdown_pulse",
            },
            "sticky": {
                "analog": True,
            },
            "core": "x_tweezer_5",
        },
        "x_tweezer_6": {
            "singleInput": {
                "port": ('con1', 5, 7),
            },
            "intermediate_frequency": 95384615,
            "operations": {
                "hold": "zero_pulse",
                "const": "const_pulse",
                "rampup": "rampup_pulse",
                "rampdown": "rampdown_pulse",
            },
            "sticky": {
                "analog": True,
            },
            "core": "x_tweezer_6",
        },
        "x_tweezer_7": {
            "singleInput": {
                "port": ('con1', 5, 7),
            },
            "intermediate_frequency": 98461538,
            "operations": {
                "hold": "zero_pulse",
                "const": "const_pulse",
                "rampup": "rampup_pulse",
                "rampdown": "rampdown_pulse",
            },
            "sticky": {
                "analog": True,
            },
            "core": "x_tweezer_7",
        },
        "x_tweezer_8": {
            "singleInput": {
                "port": ('con1', 5, 7),
            },
            "intermediate_frequency": 101538461,
            "operations": {
                "hold": "zero_pulse",
                "const": "const_pulse",
                "rampup": "rampup_pulse",
                "rampdown": "rampdown_pulse",
            },
            "sticky": {
                "analog": True,
            },
            "core": "x_tweezer_8",
        },
        "x_tweezer_9": {
            "singleInput": {
                "port": ('con1', 5, 7),
            },
            "intermediate_frequency": 104615384,
            "operations": {
                "hold": "zero_pulse",
                "const": "const_pulse",
                "rampup": "rampup_pulse",
                "rampdown": "rampdown_pulse",
            },
            "sticky": {
                "analog": True,
            },
            "core": "x_tweezer_9",
        },
        "x_tweezer_10": {
            "singleInput": {
                "port": ('con1', 5, 7),
            },
            "intermediate_frequency": 107692307,
            "operations": {
                "hold": "zero_pulse",
                "const": "const_pulse",
                "rampup": "rampup_pulse",
                "rampdown": "rampdown_pulse",
            },
            "sticky": {
                "analog": True,
            },
            "core": "x_tweezer_10",
        },
        "x_tweezer_11": {
            "singleInput": {
                "port": ('con1', 5, 7),
            },
            "intermediate_frequency": 110769230,
            "operations": {
                "hold": "zero_pulse",
                "const": "const_pulse",
                "rampup": "rampup_pulse",
                "rampdown": "rampdown_pulse",
            },
            "sticky": {
                "analog": True,
            },
            "core": "x_tweezer_11",
        },
        "x_tweezer_12": {
            "singleInput": {
                "port": ('con1', 5, 7),
            },
            "intermediate_frequency": 113846153,
            "operations": {
                "hold": "zero_pulse",
                "const": "const_pulse",
                "rampup": "rampup_pulse",
                "rampdown": "rampdown_pulse",
            },
            "sticky": {
                "analog": True,
            },
            "core": "x_tweezer_12",
        },
        "x_tweezer_13": {
            "singleInput": {
                "port": ('con1', 5, 7),
            },
            "intermediate_frequency": 116923076,
            "operations": {
                "hold": "zero_pulse",
                "const": "const_pulse",
                "rampup": "rampup_pulse",
                "rampdown": "rampdown_pulse",
            },
            "sticky": {
                "analog": True,
            },
            "core": "x_tweezer_13",
        },
        "x_tweezer_14": {
            "singleInput": {
                "port": ('con1', 5, 7),
            },
            "intermediate_frequency": 120000000,
            "operations": {
                "hold": "zero_pulse",
                "const": "const_pulse",
                "rampup": "rampup_pulse",
                "rampdown": "rampdown_pulse",
            },
            "sticky": {
                "analog": True,
            },
            "core": "x_tweezer_14",
        },
        "y_tweezer_1": {
            "singleInput": {
                "port": ('con1', 5, 8),
            },
            "intermediate_frequency": 80000000,
            "operations": {
                "hold": "zero_pulse",
                "const": "const_pulse",
                "rampup": "rampup_pulse",
                "rampdown": "rampdown_pulse",
            },
            "sticky": {
                "analog": True,
            },
            "core": "y_tweezer_1",
        },
        "detector": {
            "singleInput": {
                "port": ('con1', 5, 7),
            },
            "intermediate_frequency": 0,
            "operations": {
                "readout": "readout_zero_pulse",
            },
            "outputs": {
                "out1": ('con1', 5, 1),
            },
            "time_of_flight": 28,
            "smearing": 0,
        },
    },
    "pulses": {
        "const_pulse": {
            "operation": "control",
            "length": 1000,
            "waveforms": {
                "single": "const_wf",
            },
        },
        "rampup_pulse": {
            "operation": "control",
            "length": 1000,
            "waveforms": {
                "single": "rampup_wf",
            },
        },
        "rampdown_pulse": {
            "operation": "control",
            "length": 1000,
            "waveforms": {
                "single": "rampdown_wf",
            },
        },
        "zero_pulse": {
            "operation": "control",
            "length": 1000,
            "waveforms": {
                "single": "zero_wf",
            },
        },
        "readout_zero_pulse": {
            "operation": "measurement",
            "length": 1004000,
            "waveforms": {
                "single": "zero_wf",
            },
            "digital_marker": "ON",
            "integration_weights": {
                "constant": "constant_weights",
            },
        },
    },
    "waveforms": {
        "const_wf": {
            "type": "constant",
            "sample": 0.028564453125,
        },
        "zero_wf": {
            "type": "constant",
            "sample": 0.0,
        },
        "rampup_wf": {
            "type": "arbitrary",
            "samples": [0.0, 8.054921820450598e-11, 6.444102808002702e-10, 2.1749777038497308e-09, 5.155811327497665e-09, 1.0070718929679587e-08, 1.740383878172955e-08, 2.7639722127082575e-08, 4.1263415562662745e-08, 5.876054330527479e-08, 8.061738932247566e-08, 1.0732097930837483e-07, 1.3935916248721873e-07, 1.772206932232104e-07, 2.2139531241875705e-07, 2.7237382868136184e-07, 3.3064819924070854e-07, 3.967116105972145e-07, 4.7105855888049704e-07, 5.541849299033963e-07, 6.465880788875831e-07, 7.487669098466552e-07, 8.612219546033584e-07, 9.844554514266362e-07, 1.118971423266595e-06, 1.2652757555702262e-06, 1.4238762736591323e-06, 1.5952828196514029e-06, 1.7800073289075753e-06, 1.9785639059848213e-06, 2.19146890007959e-06, 2.4192409799395067e-06, 2.6624012082309447e-06, 2.921473115338769e-06, 3.196982772583153e-06, 3.4894588648380375e-06, 3.7994327625279163e-06, 4.127438592992523e-06, 4.474013311193619e-06, 4.839696769756137e-06, 5.2250317883173075e-06, 5.630564222174812e-06, 6.056843030208314e-06, 6.504420342069926e-06, 6.973851524611942e-06, 7.465695247544308e-06, 7.980513548310847e-06, 8.518871896150085e-06, 9.08133925534433e-06, 9.668488147627712e-06, 1.0280894713742635e-05, 1.0919138774127786e-05, 1.1583803888724872e-05, 1.2275477415881649e-05, 1.2994750570342692e-05, 1.3742218480312877e-05, 1.4518480243572278e-05, 1.53241389826352e-05, 1.615980189893013e-05, 1.7026080326001102e-05, 1.7923589781693163e-05, 1.885295001933305e-05, 1.981478507787315e-05, 2.080972333098782e-05, 2.1838397535122486e-05, 2.2901444876458802e-05, 2.3999507016803276e-05, 2.513323013837587e-05, 2.630326498748611e-05, 2.7510266917090277e-05, 2.875489592820735e-05, 3.00378167101922e-05, 3.13596986798464e-05, 3.2721216019356287e-05, 3.4123047713049107e-05, 3.5565877582954144e-05, 3.705039432315594e-05, 3.857729153293282e-05, 4.014726774866489e-05, 4.176102647450398e-05, 4.3419276211796144e-05, 4.5122730487243156e-05, 4.687210787979308e-05, 4.866813204625475e-05, 5.051153174562559e-05, 5.240304086211275e-05, 5.434339842685576e-05, 5.633334863833386e-05, 5.8373640881439536e-05, 6.0465029745227506e-05, 6.260827503932238e-05, 6.480414180897308e-05, 6.705340034875019e-05, 6.935682621488803e-05, 7.171520023624001e-05, 7.412930852387262e-05, 7.659994247926027e-05, 7.912789880109731e-05, 8.171397949070444e-05, 8.43589918560407e-05, 8.706374851429786e-05, 8.982906739307994e-05, 9.265577173016568e-05, 9.554469007184562e-05, 9.849665626982265e-05, 0.00010151250947668594, 0.00010459309413993517, 0.00010773925999457175, 0.00011095186205423917, 0.00011423176060090521, 0.00011757982117310316, 0.00012099691455270622, 0.00012448391675024619, 0.000128041708988763, 0.00013167117768620639, 0.00013537321443634769, 0.00013914871598824188, 0.00014299858422420978, 0.00014692372613635369, 0.00015092505380159802, 0.00015500348435525753, 0.0001591599399631333, 0.00016339534779213444, 0.00016771063997942504, 0.0001721067536001009, 0.00017658463063338932, 0.00018114521792738134, 0.00018578946716228887, 0.00019051833481223646, 0.00019533278210558515, 0.00020023377498378149, 0.00020522228405875836, 0.00021029928456886302, 0.00021546575633332594, 0.00022072268370528043, 0.00022607105552332639, 0.00023151186506164179, 0.00023704610997865453, 0.0002426747922642685, 0.00024839891818565044, 0.0002542194982315889, 0.00026013754705542165, 0.00026615408341654353, 0.0002722701301204875, 0.0002784867139576007, 0.00028480486564031533, 0.00029122561973900875, 0.0002977500146164808, 0.00030437909236103345, 0.00031111389871817184, 0.00031795548302093686, 0.00032490489811885814, 0.0003319632003055587, 0.0003391314492450027, 0.00034641070789639955, 0.00035380204243776924, 0.00036130652218818797, 0.0003689252195287054, 0.00037665920982196205, 0.0003845095713304976, 0.00039247738513377157, 0.00040056373504390513, 0.00040876970752014324, 0.0004170963915820689, 0.0004255448787215508, 0.0004341162628134616, 0.00044281164002515856, 0.0004516321087247588, 0.0004605787693881836, 0.00046965272450503575, 0.00047885507848326734, 0.00048818693755269346, 0.0004976494096673321, 0.0005072436044066103, 0.0005169706328754192, 0.000526831607603061, 0.0005368276424410803, 0.0005469598524599972, 0.0005572293538449646, 0.0005676372637903511, 0.0005781847003932656, 0.0005888727825460547, 0.0005997026298277568, 0.0006106753623945538, 0.0006217921008692228, 0.0006330539662296042, 0.0006444620796961031, 0.0006560175626182357, 0.000667721536360245, 0.0006795751221857807, 0.0006915794411416946, 0.0007037356139409233, 0.0007160447608445155, 0.0007285080015427917, 0.0007411264550356636, 0.0007539012395121357, 0.0007668334722289892, 0.0007799242693886852, 0.0007931747460164878, 0.0008065860158368359, 0.0008201591911489708, 0.0008338953827018461, 0.0008477956995683359, 0.0008618612490187564, 0.0008760931363937124, 0.0008904924649763112, 0.0009050603358637315, 0.0009197978478381813, 0.00093470609723727, 0.0009497861778238006, 0.000965039180655, 0.0009804661939512268, 0.0009960683029641476, 0.0010118465898444143, 0.0010278021335088762, 0.0010439360095073188, 0.0010602492898887615, 0.0010767430430673479, 0.0010934183336878183, 0.001110276222490614, 0.001127317766176616, 0.0011445440172715383, 0.0011619560239900118, 0.0011795548300993508, 0.0011973414747830612, 0.0012153169925040645, 0.0012334824128677046, 0.0012518387604845238, 0.0012703870548328377, 0.001289128310121147, 0.0013080635351503795, 0.0013271937331760053, 0.001346519901770028, 0.0013660430326828937, 0.0013857641117053174, 0.0014056841185300652, 0.0014258040266137038, 0.0014461248030383357, 0.0014666474083733557, 0.0014873727965372314, 0.0015083019146593492, 0.0015294357029419234, 0.001550775094522012, 0.0015723210153336506, 0.0015940743839701174, 0.0016160361115463734, 0.0016382071015616751, 0.0016605882497623934, 0.0016831804440050632, 0.0017059845641196726, 0.00172900148177323, 0.0017522320603336106, 0.001775677154733725, 0.0017993376113360114, 0.001823214267797292, 0.0018473079529339937, 0.0018716194865877791, 0.0018961496794915823, 0.0019208993331360953, 0.0019458692396367141, 0.001971060181600958, 0.001996472931996406, 0.002022108254019148, 0.002047966900962787, 0.0020740496160880067, 0.0021003571324927266, 0.0021268901729828696, 0.0021536494499437547, 0.0021806356652121434, 0.0022078495099489624, 0.002235291664512707, 0.002262962798333572, 0.0022908635697883035, 0.002318994626075816, 0.0023473566030935756, 0.002375950125314785, 0.002404775805666379, 0.002433834245407857, 0.0024631260340109763, 0.0024926517490403122, 0.00252241195603472, 0.00255240720838971, 0.0025826380472407594, 0.00261310500134758, 0.0026438085869793537, 0.0026747493078009667, 0.00270592765476026, 0.0027373441059763003, 0.0027689991266287156, 0.0028008931688480896, 0.0028330266716074513, 0.0028654000606148666, 0.0028980137482071625, 0.002930868133244786, 0.0029639636010078316, 0.0029973005230932476, 0.0030308792573132412, 0.003064700147594896, 0.003098763523881022, 0.003133069702032269, 0.0031676189837304856, 0.0032024116563833865, 0.003237447993030504, 0.003272728252250468, 0.003308252678069622, 0.0033440214998719845, 0.003380034932310579, 0.00341629317522016, 0.0034527964135313196, 0.003489544817186031, 0.003526538541054602, 0.0035637777248540927, 0.0036012624930681896, 0.003638992954868545, 0.0036769692040376314, 0.003715191318893075, 0.0037536593622135316, 0.003792373381166084, 0.0038313334072351945, 0.0038705394561532147, 0.003909991527832473, 0.003949689606298954, 0.003989633659627576, 0.004029823639879083, 0.00407025948303857, 0.004110941108955639, 0.004151868421286219, 0.004193041307436039, 0.004234459638505784, 0.004276123269237936, 0.004318032037965315, 0.004360185766561327, 0.00440258426039194, 0.0044452273082693766, 0.0044881146824075685, 0.004531246138379347, 0.0045746214150754, 0.004618240234664999, 0.004662102302558517, 0.004706207307371707, 0.00475055492089183, 0.004795144798045534, 0.0048399765768685835, 0.004885049878477405, 0.0049303643070424605, 0.004975919449763473, 0.005021714876846464, 0.005067750141482703, 0.0051140247798294475, 0.0051605383109926154, 0.005207290237011293, 0.005254280042844121, 0.005301507196357588, 0.005348971148316205, 0.005396671332374562, 0.00544460716507131, 0.00549277804582503, 0.005541183356932018, 0.005589822463565992, 0.005638694713779708, 0.005687799438508495, 0.005737135951575727, 0.0057867035497002235, 0.005836501512505557, 0.00588652910253133, 0.005936785565246373, 0.005987270129063853, 0.0060379820053583794, 0.006088920388485, 0.0061400844558001585, 0.0061914733676846035, 0.006243086267568234, 0.006294922281956868, 0.006346980520461005, 0.006399260075826485, 0.006451760023967106, 0.0065044794239992034, 0.006557417318278142, 0.006610572732436766, 0.006663944675425781, 0.006717532139556083, 0.006771334100542998, 0.00682534951755249, 0.0068795773332492646, 0.006934016473846815, 0.006988665849159394, 0.007043524352655897, 0.007098590861515666, 0.0071538642366862, 0.007209343322942787, 0.0072650269489500105, 0.007320913927325192, 0.007377003054703687, 0.007433293111806102, 0.0074897828635073615, 0.007546471058907683, 0.007603356431405379, 0.007660437698771569, 0.007717713563226723, 0.007775182711519029, 0.007832843815004653, 0.007890695529729801, 0.007948736496514593, 0.008006965341038794, 0.008065380673929328, 0.008123981090849577, 0.008182765172590515, 0.008241731485163587, 0.008300878579895367, 0.008360204993524007, 0.008419709248297382, 0.00847938985207303, 0.008539245298419809, 0.008599274066721264, 0.008659474622280703, 0.008719845416427998, 0.008780384886628037, 0.008841091456590873, 0.008901963536383548, 0.008962999522543535, 0.009024197798193844, 0.009085556733159746, 0.009147074684087117, 0.00920874999456236, 0.009270580995233956, 0.009332566003935531, 0.009394703325810539, 0.009456991253438442, 0.009519428066962456, 0.009582012034218795, 0.009644741410867413, 0.00970761444052425, 0.009770629354894924, 0.009833784373909905, 0.009897077705861112, 0.00996050754753993, 0.01002407208437665, 0.010087769490581298, 0.010151597929285817, 0.010215555552687643, 0.010279640502194601, 0.010343850908571107, 0.010408184892085736, 0.010472640562660004, 0.010537216020018489, 0.01060190935384016, 0.010666718643910979, 0.010731641960277663, 0.01079667736340274, 0.010861822904320681, 0.010927076624795258, 0.010992436557478051, 0.011057900726068031, 0.01112346714547229, 0.01118913382196784, 0.011254898753364483, 0.011320759929168712, 0.011386715330748674, 0.011452762931500101, 0.01151890069701324, 0.011585126585240768, 0.01165143854666662, 0.011717834524475763, 0.011784312454724877, 0.011850870266513915, 0.011917505882158487, 0.011984217217363174, 0.01205100218139557, 0.012117858677261173, 0.012184784601879032, 0.012251777846258183, 0.012318836295674759, 0.012385957829849869, 0.012453140323128158, 0.012520381644656974, 0.01258767965856629, 0.012655032224149135, 0.012722437196042718, 0.012789892424410065, 0.012857395755122273, 0.012924945029941213, 0.012992538086702858, 0.013060172759500997, 0.013127846878871457, 0.013195558271976791, 0.013263304762791342, 0.013331084172286721, 0.013398894318617672, 0.01346673301730828, 0.013534598081438481, 0.01360248732183093, 0.013670398547238097, 0.013738329564529646, 0.013806278178880058, 0.013874242193956443, 0.01394221941210655, 0.014010207634546943, 0.014078204661551325, 0.01414620829263894, 0.014214216326763153, 0.0142822265625, 0.014350236798236844, 0.014418244832361059, 0.01448624846344868, 0.014554245490453055, 0.01462223371289345, 0.014690210931043557, 0.01475817494611994, 0.014826123560470356, 0.014894054577761903, 0.01496196580316907, 0.015029855043561517, 0.01509772010769172, 0.015165558806382326, 0.015233368952713277, 0.01530114836220866, 0.015368894853023207, 0.015436606246128541, 0.015504280365499005, 0.01557191503829714, 0.015639508095058784, 0.01570705736987773, 0.01577456070058993, 0.01584201592895728, 0.015909420900850867, 0.01597677346643371, 0.016044071480343022, 0.016111312801871842, 0.016178495295150128, 0.01624561682932524, 0.01631267527874182, 0.016379668523120963, 0.016446594447738827, 0.01651345094360443, 0.016580235907636826, 0.01664694724284151, 0.01671358285848609, 0.016780140670275123, 0.01684661860052424, 0.016913014578333385, 0.016979326539759233, 0.01704555242798676, 0.017111690193499902, 0.017177737794251326, 0.01724369319583129, 0.01730955437163552, 0.017375319303032162, 0.01744098597952771, 0.01750655239893197, 0.017572016567521945, 0.017637376500204742, 0.017702630220679322, 0.01776777576159726, 0.017832811164722333, 0.017897734481089028, 0.017962543771159842, 0.018027237104981515, 0.01809181256234, 0.018156268232914264, 0.01822060221642889, 0.018284812622805402, 0.018348897572312357, 0.018412855195714183, 0.018476683634418702, 0.018540381040623347, 0.01860394557746007, 0.018667375419138887, 0.018730668751090092, 0.018793823770105075, 0.01885683868447575, 0.018919711714132585, 0.0189824410907812, 0.019045025058037544, 0.019107461871561558, 0.019169749799189457, 0.019231887121064464, 0.019293872129766042, 0.019355703130437638, 0.01941737844091288, 0.01947889639184025, 0.019540255326806154, 0.019601453602456465, 0.01966248958861645, 0.019723361668409125, 0.019784068238371966, 0.019844607708572003, 0.019904978502719294, 0.019965179058278736, 0.02002520782658019, 0.020085063272926966, 0.02014474387670262, 0.02020424813147599, 0.020263574545104628, 0.02032272163983641, 0.020381687952409484, 0.02044047203415042, 0.020499072451070674, 0.0205574877839612, 0.02061571662848541, 0.020673757595270202, 0.020731609309995343, 0.02078927041348097, 0.020846739561773277, 0.020904015426228426, 0.02096109669359462, 0.021017982066092317, 0.021074670261492637, 0.021131160013193893, 0.021187450070296307, 0.02124353919767481, 0.02129942617604999, 0.021355109802057216, 0.0214105888883138, 0.021465862263484334, 0.021520928772344104, 0.021575787275840603, 0.021630436651153183, 0.021684875791750734, 0.021739103607447508, 0.021793119024457002, 0.021846920985443916, 0.021900508449574217, 0.021953880392563234, 0.022007035806721857, 0.022059973701000796, 0.022112693101032893, 0.022165193049173512, 0.022217472604538994, 0.02226953084304313, 0.02232136685743177, 0.022372979757315396, 0.02242436866919984, 0.022475532736515, 0.02252647111964162, 0.022577182995936144, 0.022627667559753626, 0.022677924022468664, 0.02272795161249444, 0.022777749575299776, 0.02282731717342427, 0.022876653686491506, 0.02292575841122029, 0.022974630661434004, 0.02302326976806798, 0.02307167507917497, 0.02311984595992869, 0.023167781792625436, 0.023215481976683792, 0.02326294592864241, 0.02331017308215588, 0.023357162887988708, 0.02340391481400738, 0.023450428345170554, 0.0234967029835173, 0.023542738248153533, 0.023588533675236528, 0.023634088817957536, 0.023679403246522596, 0.02372447654813142, 0.02376930832695447, 0.02381389820410817, 0.02385824581762829, 0.023902350822441486, 0.023946212890334998, 0.023989831709924605, 0.024033206986620658, 0.024076338442592434, 0.02411922581673062, 0.02416186886460806, 0.02420426735843867, 0.024246421087034686, 0.024288329855762063, 0.024329993486494218, 0.02437141181756396, 0.02441258470371378, 0.02445351201604436, 0.02449419364196143, 0.024534629485120918, 0.024574819465372426, 0.024614763518701045, 0.02465446159716753, 0.024693913668846785, 0.024733119717764804, 0.024772079743833917, 0.02481079376278647, 0.024849261806106925, 0.02488748392096237, 0.024925460170131454, 0.024963190631931805, 0.025000675400145906, 0.025037914583945397, 0.02507490830781397, 0.02511165671146868, 0.025148159949779838, 0.02518441819268942, 0.025220431625128013, 0.025256200446930374, 0.02529172487274953, 0.025327005131969494, 0.025362041468616613, 0.025396834141269514, 0.02543138342296773, 0.025465689601118977, 0.025499752977405105, 0.025533573867686756, 0.02556715260190675, 0.025600489523992166, 0.025633584991755214, 0.02566643937679284, 0.025699053064385132, 0.025731426453392547, 0.025763559956151906, 0.025795453998371284, 0.025827109019023697, 0.025858525470239736, 0.02588970381719903, 0.025920644538020645, 0.025951348123652417, 0.02598181507775924, 0.02601204591661029, 0.02604204116896528, 0.026071801375959686, 0.026101327090989022, 0.026130618879592143, 0.026159677319333625, 0.026188502999685215, 0.026217096521906423, 0.026245458498924183, 0.026273589555211696, 0.026301490326666427, 0.026329161460487294, 0.026356603615051037, 0.026383817459787857, 0.026410803675056247, 0.02643756295201713, 0.026464095992507274, 0.02649040350891199, 0.026516486224037215, 0.026542344870980852, 0.026567980193003594, 0.026593392943399043, 0.026618583885363284, 0.026643553791863905, 0.026668303445508416, 0.026692833638412218, 0.026717145172066005, 0.026741238857202705, 0.02676511551366399, 0.026788775970266274, 0.02681222106466639, 0.02683545164322677, 0.026858468560880328, 0.026881272680994935, 0.026903864875237604, 0.026926246023438325, 0.026948417013453626, 0.026970378741029883, 0.026992132109666347, 0.027013678030477987, 0.027035017422058077, 0.02705615121034065, 0.027077080328462767, 0.027097805716626646, 0.027118328321961666, 0.027138649098386296, 0.027158769006469935, 0.02717868901329468, 0.027198410092317108, 0.027217933223229972, 0.027237259391823997, 0.02725638958984962, 0.027275324814878855, 0.027294066070167166, 0.02731261436451548, 0.027330970712132297, 0.027349136132495937, 0.027367111650216942, 0.02738489829490065, 0.02740249710100999, 0.02741990910772846, 0.027437135358823386, 0.027454176902509383, 0.027471034791312184, 0.02748771008193265, 0.02750420383511124, 0.02752051711549268, 0.027536650991491125, 0.027552606535155587, 0.027568384822035854, 0.02758398693104877, 0.027599413944345, 0.027614666947176198, 0.02762974702776273, 0.02764465527716182, 0.02765939278913627, 0.02767396066002369, 0.027688359988606286, 0.027702591875981245, 0.027716657425431664, 0.02773055774229816, 0.02774429393385103, 0.027757867109163167, 0.027771278378983515, 0.027784528855611317, 0.02779761965277101, 0.02781055188548787, 0.027823326669964343, 0.02783594512345721, 0.027848408364155485, 0.027860717511059077, 0.027872873683858306, 0.027884878002814223, 0.02789673158863976, 0.02790843556238176, 0.027919991045303894, 0.027931399158770395, 0.027942661024130774, 0.02795377776260545, 0.027964750495172244, 0.027975580342453944, 0.027986268424606733, 0.02799681586120965, 0.028007223771155033, 0.028017493272540002, 0.028027625482558924, 0.02803762151739694, 0.02804748249212458, 0.02805720952059339, 0.02806680371533267, 0.028076266187447307, 0.02808559804651673, 0.028094800400494967, 0.028103874355611812, 0.02811282101627524, 0.028121641484974837, 0.02813033686218654, 0.028138908246278446, 0.028147356733417932, 0.028155683417479854, 0.0281638893899561, 0.028171975739866226, 0.0281799435536695, 0.028187793915178037, 0.028195527905471293, 0.028203146602811813, 0.028210651082562228, 0.028218042417103604, 0.02822532167575499, 0.02823248992469444, 0.028239548226881146, 0.028246497641979063, 0.028253339226281825, 0.028260074032638968, 0.02826670311038352, 0.028273227505260994, 0.028279648259359687, 0.028285966411042394, 0.02829218299487951, 0.028298299041583454, 0.028304315577944574, 0.028310233626768412, 0.028316054206814354, 0.028321778332735734, 0.02832740701502134, 0.028332941259938363, 0.028338382069476673, 0.028343730441294724, 0.02834898736866668, 0.028354153840431138, 0.02835923084094124, 0.02836421935001622, 0.028369120342894415, 0.028373934790187766, 0.028378663657837713, 0.028383307907072622, 0.02838786849436661, 0.028392346371399903, 0.028396742485020575, 0.028401057777207868, 0.02840529318503687, 0.028409449640644742, 0.028413528071198402, 0.028417529398863647, 0.028421454540775794, 0.028425304409011764, 0.028429079910563655, 0.028432781947313794, 0.028436411416011238, 0.028439969208249753, 0.028443456210447294, 0.0284468733038269, 0.0284502213643991, 0.02845350126294576, 0.02845671386500543, 0.028459860030860068, 0.028462940615523312, 0.02846595646873018, 0.028468908434928154, 0.02847179735326983, 0.02847462405760692, 0.028477389376485706, 0.028480094133143962, 0.0284827391455093, 0.028485325226198906, 0.028487853182520742, 0.028490323816476128, 0.028492737924763763, 0.028495096298785112, 0.028497399724651255, 0.028499648983191024, 0.028501844849960677, 0.028503988095254777, 0.028506079484118565, 0.028508119776361668, 0.028510109726573144, 0.02851205008413789, 0.028513941593254374, 0.028515784992953742, 0.028517581017120208, 0.02851933039451276, 0.028521033848788204, 0.0285226920985255, 0.02852430585725134, 0.028525875833467072, 0.028527402730676846, 0.028528887247417048, 0.028530330077286954, 0.02853173190898065, 0.028533093426320155, 0.028534415308289807, 0.02853569822907179, 0.02853694285808291, 0.028538149860012515, 0.028539319894861626, 0.0285404536179832, 0.028541551680123543, 0.028542614727464877, 0.028543643401669018, 0.028544638339922126, 0.028545600174980666, 0.0285465295352183, 0.028547427044673997, 0.02854829332310107, 0.028549128986017365, 0.02854993464475643, 0.028550710906519693, 0.02855145837442965, 0.02855217764758412, 0.028552869321111278, 0.028553533986225874, 0.028554172230286255, 0.02855478463685237, 0.028555371785744653, 0.028555934253103845, 0.028556472611451687, 0.02855698742975246, 0.028557479273475392, 0.02855794870465793, 0.02855839628196979, 0.028558822560777825, 0.028559228093211684, 0.02855961342823024, 0.028559979111688807, 0.028560325686407012, 0.028560653692237467, 0.028560963666135163, 0.028561256142227417, 0.028561531651884662, 0.02856179072379177, 0.028562033884020063, 0.02856226165609992, 0.02856247456109401, 0.028562673117671092, 0.028562857842180347, 0.028563029248726342, 0.028563187849244432, 0.02856333415357673, 0.028563468669548574, 0.028563591903045398, 0.028563704358090154, 0.028563806536921112, 0.028563898940070095, 0.028563982066441118, 0.028564056413389403, 0.028564122476800763, 0.028564180751171325, 0.02856423172968758, 0.02856427590430678, 0.028564313765837512, 0.02856434580402069, 0.028564372507610677, 0.028564394364456697, 0.02856441186158444, 0.028564425485277874, 0.028564435721161217, 0.028564443054281068, 0.028564447969188677, 0.028564450950022295, 0.02856445248058972, 0.028564453044450787],
            "sampling_rate": 1000000000.0,
        },
        "rampdown_wf": {
            "type": "arbitrary",
            "samples": [0.0, -8.054921820450598e-11, -6.444102808002702e-10, -2.1749777038497308e-09, -5.155811327497665e-09, -1.0070718929679587e-08, -1.740383878172955e-08, -2.7639722127082575e-08, -4.1263415562662745e-08, -5.876054330527479e-08, -8.061738932247566e-08, -1.0732097930837483e-07, -1.3935916248721873e-07, -1.772206932232104e-07, -2.2139531241875705e-07, -2.7237382868136184e-07, -3.3064819924070854e-07, -3.967116105972145e-07, -4.7105855888049704e-07, -5.541849299033963e-07, -6.465880788875831e-07, -7.487669098466552e-07, -8.612219546033584e-07, -9.844554514266362e-07, -1.118971423266595e-06, -1.2652757555702262e-06, -1.4238762736591323e-06, -1.5952828196514029e-06, -1.7800073289075753e-06, -1.9785639059848213e-06, -2.19146890007959e-06, -2.4192409799395067e-06, -2.6624012082309447e-06, -2.921473115338769e-06, -3.196982772583153e-06, -3.4894588648380375e-06, -3.7994327625279163e-06, -4.127438592992523e-06, -4.474013311193619e-06, -4.839696769756137e-06, -5.2250317883173075e-06, -5.630564222174812e-06, -6.056843030208314e-06, -6.504420342069926e-06, -6.973851524611942e-06, -7.465695247544308e-06, -7.980513548310847e-06, -8.518871896150085e-06, -9.08133925534433e-06, -9.668488147627712e-06, -1.0280894713742635e-05, -1.0919138774127786e-05, -1.1583803888724872e-05, -1.2275477415881649e-05, -1.2994750570342692e-05, -1.3742218480312877e-05, -1.4518480243572278e-05, -1.53241389826352e-05, -1.615980189893013e-05, -1.7026080326001102e-05, -1.7923589781693163e-05, -1.885295001933305e-05, -1.981478507787315e-05, -2.080972333098782e-05, -2.1838397535122486e-05, -2.2901444876458802e-05, -2.3999507016803276e-05, -2.513323013837587e-05, -2.630326498748611e-05, -2.7510266917090277e-05, -2.875489592820735e-05, -3.00378167101922e-05, -3.13596986798464e-05, -3.2721216019356287e-05, -3.4123047713049107e-05, -3.5565877582954144e-05, -3.705039432315594e-05, -3.857729153293282e-05, -4.014726774866489e-05, -4.176102647450398e-05, -4.3419276211796144e-05, -4.5122730487243156e-05, -4.687210787979308e-05, -4.866813204625475e-05, -5.051153174562559e-05, -5.240304086211275e-05, -5.434339842685576e-05, -5.633334863833386e-05, -5.8373640881439536e-05, -6.0465029745227506e-05, -6.260827503932238e-05, -6.480414180897308e-05, -6.705340034875019e-05, -6.935682621488803e-05, -7.171520023624001e-05, -7.412930852387262e-05, -7.659994247926027e-05, -7.912789880109731e-05, -8.171397949070444e-05, -8.43589918560407e-05, -8.706374851429786e-05, -8.982906739307994e-05, -9.265577173016568e-05, -9.554469007184562e-05, -9.849665626982265e-05, -0.00010151250947668594, -0.00010459309413993517, -0.00010773925999457175, -0.00011095186205423917, -0.00011423176060090521, -0.00011757982117310316, -0.00012099691455270622, -0.00012448391675024619, -0.000128041708988763, -0.00013167117768620639, -0.00013537321443634769, -0.00013914871598824188, -0.00014299858422420978, -0.00014692372613635369, -0.00015092505380159802, -0.00015500348435525753, -0.0001591599399631333, -0.00016339534779213444, -0.00016771063997942504, -0.0001721067536001009, -0.00017658463063338932, -0.00018114521792738134, -0.00018578946716228887, -0.00019051833481223646, -0.00019533278210558515, -0.00020023377498378149, -0.00020522228405875836, -0.00021029928456886302, -0.00021546575633332594, -0.00022072268370528043, -0.00022607105552332639, -0.00023151186506164179, -0.00023704610997865453, -0.0002426747922642685, -0.00024839891818565044, -0.0002542194982315889, -0.00026013754705542165, -0.00026615408341654353, -0.0002722701301204875, -0.0002784867139576007, -0.00028480486564031533, -0.00029122561973900875, -0.0002977500146164808, -0.00030437909236103345, -0.00031111389871817184, -0.00031795548302093686, -0.00032490489811885814, -0.0003319632003055587, -0.0003391314492450027, -0.00034641070789639955, -0.00035380204243776924, -0.00036130652218818797, -0.0003689252195287054, -0.00037665920982196205, -0.0003845095713304976, -0.00039247738513377157, -0.00040056373504390513, -0.00040876970752014324, -0.0004170963915820689, -0.0004255448787215508, -0.0004341162628134616, -0.00044281164002515856, -0.0004516321087247588, -0.0004605787693881836, -0.00046965272450503575, -0.00047885507848326734, -0.00048818693755269346, -0.0004976494096673321, -0.0005072436044066103, -0.0005169706328754192, -0.000526831607603061, -0.0005368276424410803, -0.0005469598524599972, -0.0005572293538449646, -0.0005676372637903511, -0.0005781847003932656, -0.0005888727825460547, -0.0005997026298277568, -0.0006106753623945538, -0.0006217921008692228, -0.0006330539662296042, -0.0006444620796961031, -0.0006560175626182357, -0.000667721536360245, -0.0006795751221857807, -0.0006915794411416946, -0.0007037356139409233, -0.0007160447608445155, -0.0007285080015427917, -0.0007411264550356636, -0.0007539012395121357, -0.0007668334722289892, -0.0007799242693886852, -0.0007931747460164878, -0.0008065860158368359, -0.0008201591911489708, -0.0008338953827018461, -0.0008477956995683359, -0.0008618612490187564, -0.0008760931363937124, -0.0008904924649763112, -0.0009050603358637315, -0.0009197978478381813, -0.00093470609723727, -0.0009497861778238006, -0.000965039180655, -0.0009804661939512268, -0.0009960683029641476, -0.0010118465898444143, -0.0010278021335088762, -0.0010439360095073188, -0.0010602492898887615, -0.0010767430430673479, -0.0010934183336878183, -0.001110276222490614, -0.001127317766176616, -0.0011445440172715383, -0.0011619560239900118, -0.0011795548300993508, -0.0011973414747830612, -0.0012153169925040645, -0.0012334824128677046, -0.0012518387604845238, -0.0012703870548328377, -0.001289128310121147, -0.0013080635351503795, -0.0013271937331760053, -0.001346519901770028, -0.0013660430326828937, -0.0013857641117053174, -0.0014056841185300652, -0.0014258040266137038, -0.0014461248030383357, -0.0014666474083733557, -0.0014873727965372314, -0.0015083019146593492, -0.0015294357029419234, -0.001550775094522012, -0.0015723210153336506, -0.0015940743839701174, -0.0016160361115463734, -0.0016382071015616751, -0.0016605882497623934, -0.0016831804440050632, -0.0017059845641196726, -0.00172900148177323, -0.0017522320603336106, -0.001775677154733725, -0.0017993376113360114, -0.001823214267797292, -0.0018473079529339937, -0.0018716194865877791, -0.0018961496794915823, -0.0019208993331360953, -0.0019458692396367141, -0.001971060181600958, -0.001996472931996406, -0.002022108254019148, -0.002047966900962787, -0.0020740496160880067, -0.0021003571324927266, -0.0021268901729828696, -0.0021536494499437547, -0.0021806356652121434, -0.0022078495099489624, -0.002235291664512707, -0.002262962798333572, -0.0022908635697883035, -0.002318994626075816, -0.0023473566030935756, -0.002375950125314785, -0.002404775805666379, -0.002433834245407857, -0.0024631260340109763, -0.0024926517490403122, -0.00252241195603472, -0.00255240720838971, -0.0025826380472407594, -0.00261310500134758, -0.0026438085869793537, -0.0026747493078009667, -0.00270592765476026, -0.0027373441059763003, -0.0027689991266287156, -0.0028008931688480896, -0.0028330266716074513, -0.0028654000606148666, -0.0028980137482071625, -0.002930868133244786, -0.0029639636010078316, -0.0029973005230932476, -0.0030308792573132412, -0.003064700147594896, -0.003098763523881022, -0.003133069702032269, -0.0031676189837304856, -0.0032024116563833865, -0.003237447993030504, -0.003272728252250468, -0.003308252678069622, -0.0033440214998719845, -0.003380034932310579, -0.00341629317522016, -0.0034527964135313196, -0.003489544817186031, -0.003526538541054602, -0.0035637777248540927, -0.0036012624930681896, -0.003638992954868545, -0.0036769692040376314, -0.003715191318893075, -0.0037536593622135316, -0.003792373381166084, -0.0038313334072351945, -0.0038705394561532147, -0.003909991527832473, -0.003949689606298954, -0.003989633659627576, -0.004029823639879083, -0.00407025948303857, -0.004110941108955639, -0.004151868421286219, -0.004193041307436039, -0.004234459638505784, -0.004276123269237936, -0.004318032037965315, -0.004360185766561327, -0.00440258426039194, -0.0044452273082693766, -0.0044881146824075685, -0.004531246138379347, -0.0045746214150754, -0.004618240234664999, -0.004662102302558517, -0.004706207307371707, -0.00475055492089183, -0.004795144798045534, -0.0048399765768685835, -0.004885049878477405, -0.0049303643070424605, -0.004975919449763473, -0.005021714876846464, -0.005067750141482703, -0.0051140247798294475, -0.0051605383109926154, -0.005207290237011293, -0.005254280042844121, -0.005301507196357588, -0.005348971148316205, -0.005396671332374562, -0.00544460716507131, -0.00549277804582503, -0.005541183356932018, -0.005589822463565992, -0.005638694713779708, -0.005687799438508495, -0.005737135951575727, -0.0057867035497002235, -0.005836501512505557, -0.00588652910253133, -0.005936785565246373, -0.005987270129063853, -0.0060379820053583794, -0.006088920388485, -0.0061400844558001585, -0.0061914733676846035, -0.006243086267568234, -0.006294922281956868, -0.006346980520461005, -0.006399260075826485, -0.006451760023967106, -0.0065044794239992034, -0.006557417318278142, -0.006610572732436766, -0.006663944675425781, -0.006717532139556083, -0.006771334100542998, -0.00682534951755249, -0.0068795773332492646, -0.006934016473846815, -0.006988665849159394, -0.007043524352655897, -0.007098590861515666, -0.0071538642366862, -0.007209343322942787, -0.0072650269489500105, -0.007320913927325192, -0.007377003054703687, -0.007433293111806102, -0.0074897828635073615, -0.007546471058907683, -0.007603356431405379, -0.007660437698771569, -0.007717713563226723, -0.007775182711519029, -0.007832843815004653, -0.007890695529729801, -0.007948736496514593, -0.008006965341038794, -0.008065380673929328, -0.008123981090849577, -0.008182765172590515, -0.008241731485163587, -0.008300878579895367, -0.008360204993524007, -0.008419709248297382, -0.00847938985207303, -0.008539245298419809, -0.008599274066721264, -0.008659474622280703, -0.008719845416427998, -0.008780384886628037, -0.008841091456590873, -0.008901963536383548, -0.008962999522543535, -0.009024197798193844, -0.009085556733159746, -0.009147074684087117, -0.00920874999456236, -0.009270580995233956, -0.009332566003935531, -0.009394703325810539, -0.009456991253438442, -0.009519428066962456, -0.009582012034218795, -0.009644741410867413, -0.00970761444052425, -0.009770629354894924, -0.009833784373909905, -0.009897077705861112, -0.00996050754753993, -0.01002407208437665, -0.010087769490581298, -0.010151597929285817, -0.010215555552687643, -0.010279640502194601, -0.010343850908571107, -0.010408184892085736, -0.010472640562660004, -0.010537216020018489, -0.01060190935384016, -0.010666718643910979, -0.010731641960277663, -0.01079667736340274, -0.010861822904320681, -0.010927076624795258, -0.010992436557478051, -0.011057900726068031, -0.01112346714547229, -0.01118913382196784, -0.011254898753364483, -0.011320759929168712, -0.011386715330748674, -0.011452762931500101, -0.01151890069701324, -0.011585126585240768, -0.01165143854666662, -0.011717834524475763, -0.011784312454724877, -0.011850870266513915, -0.011917505882158487, -0.011984217217363174, -0.01205100218139557, -0.012117858677261173, -0.012184784601879032, -0.012251777846258183, -0.012318836295674759, -0.012385957829849869, -0.012453140323128158, -0.012520381644656974, -0.01258767965856629, -0.012655032224149135, -0.012722437196042718, -0.012789892424410065, -0.012857395755122273, -0.012924945029941213, -0.012992538086702858, -0.013060172759500997, -0.013127846878871457, -0.013195558271976791, -0.013263304762791342, -0.013331084172286721, -0.013398894318617672, -0.01346673301730828, -0.013534598081438481, -0.01360248732183093, -0.013670398547238097, -0.013738329564529646, -0.013806278178880058, -0.013874242193956443, -0.01394221941210655, -0.014010207634546943, -0.014078204661551325, -0.01414620829263894, -0.014214216326763153, -0.0142822265625, -0.014350236798236844, -0.014418244832361059, -0.01448624846344868, -0.014554245490453055, -0.01462223371289345, -0.014690210931043557, -0.01475817494611994, -0.014826123560470356, -0.014894054577761903, -0.01496196580316907, -0.015029855043561517, -0.01509772010769172, -0.015165558806382326, -0.015233368952713277, -0.01530114836220866, -0.015368894853023207, -0.015436606246128541, -0.015504280365499005, -0.01557191503829714, -0.015639508095058784, -0.01570705736987773, -0.01577456070058993, -0.01584201592895728, -0.015909420900850867, -0.01597677346643371, -0.016044071480343022, -0.016111312801871842, -0.016178495295150128, -0.01624561682932524, -0.01631267527874182, -0.016379668523120963, -0.016446594447738827, -0.01651345094360443, -0.016580235907636826, -0.01664694724284151, -0.01671358285848609, -0.016780140670275123, -0.01684661860052424, -0.016913014578333385, -0.016979326539759233, -0.01704555242798676, -0.017111690193499902, -0.017177737794251326, -0.01724369319583129, -0.01730955437163552, -0.017375319303032162, -0.01744098597952771, -0.01750655239893197, -0.017572016567521945, -0.017637376500204742, -0.017702630220679322, -0.01776777576159726, -0.017832811164722333, -0.017897734481089028, -0.017962543771159842, -0.018027237104981515, -0.01809181256234, -0.018156268232914264, -0.01822060221642889, -0.018284812622805402, -0.018348897572312357, -0.018412855195714183, -0.018476683634418702, -0.018540381040623347, -0.01860394557746007, -0.018667375419138887, -0.018730668751090092, -0.018793823770105075, -0.01885683868447575, -0.018919711714132585, -0.0189824410907812, -0.019045025058037544, -0.019107461871561558, -0.019169749799189457, -0.019231887121064464, -0.019293872129766042, -0.019355703130437638, -0.01941737844091288, -0.01947889639184025, -0.019540255326806154, -0.019601453602456465, -0.01966248958861645, -0.019723361668409125, -0.019784068238371966, -0.019844607708572003, -0.019904978502719294, -0.019965179058278736, -0.02002520782658019, -0.020085063272926966, -0.02014474387670262, -0.02020424813147599, -0.020263574545104628, -0.02032272163983641, -0.020381687952409484, -0.02044047203415042, -0.020499072451070674, -0.0205574877839612, -0.02061571662848541, -0.020673757595270202, -0.020731609309995343, -0.02078927041348097, -0.020846739561773277, -0.020904015426228426, -0.02096109669359462, -0.021017982066092317, -0.021074670261492637, -0.021131160013193893, -0.021187450070296307, -0.02124353919767481, -0.02129942617604999, -0.021355109802057216, -0.0214105888883138, -0.021465862263484334, -0.021520928772344104, -0.021575787275840603, -0.021630436651153183, -0.021684875791750734, -0.021739103607447508, -0.021793119024457002, -0.021846920985443916, -0.021900508449574217, -0.021953880392563234, -0.022007035806721857, -0.022059973701000796, -0.022112693101032893, -0.022165193049173512, -0.022217472604538994, -0.02226953084304313, -0.02232136685743177, -0.022372979757315396, -0.02242436866919984, -0.022475532736515, -0.02252647111964162, -0.022577182995936144, -0.022627667559753626, -0.022677924022468664, -0.02272795161249444, -0.022777749575299776, -0.02282731717342427, -0.022876653686491506, -0.02292575841122029, -0.022974630661434004, -0.02302326976806798, -0.02307167507917497, -0.02311984595992869, -0.023167781792625436, -0.023215481976683792, -0.02326294592864241, -0.02331017308215588, -0.023357162887988708, -0.02340391481400738, -0.023450428345170554, -0.0234967029835173, -0.023542738248153533, -0.023588533675236528, -0.023634088817957536, -0.023679403246522596, -0.02372447654813142, -0.02376930832695447, -0.02381389820410817, -0.02385824581762829, -0.023902350822441486, -0.023946212890334998, -0.023989831709924605, -0.024033206986620658, -0.024076338442592434, -0.02411922581673062, -0.02416186886460806, -0.02420426735843867, -0.024246421087034686, -0.024288329855762063, -0.024329993486494218, -0.02437141181756396, -0.02441258470371378, -0.02445351201604436, -0.02449419364196143, -0.024534629485120918, -0.024574819465372426, -0.024614763518701045, -0.02465446159716753, -0.024693913668846785, -0.024733119717764804, -0.024772079743833917, -0.02481079376278647, -0.024849261806106925, -0.02488748392096237, -0.024925460170131454, -0.024963190631931805, -0.025000675400145906, -0.025037914583945397, -0.02507490830781397, -0.02511165671146868, -0.025148159949779838, -0.02518441819268942, -0.025220431625128013, -0.025256200446930374, -0.02529172487274953, -0.025327005131969494, -0.025362041468616613, -0.025396834141269514, -0.02543138342296773, -0.025465689601118977, -0.025499752977405105, -0.025533573867686756, -0.02556715260190675, -0.025600489523992166, -0.025633584991755214, -0.02566643937679284, -0.025699053064385132, -0.025731426453392547, -0.025763559956151906, -0.025795453998371284, -0.025827109019023697, -0.025858525470239736, -0.02588970381719903, -0.025920644538020645, -0.025951348123652417, -0.02598181507775924, -0.02601204591661029, -0.02604204116896528, -0.026071801375959686, -0.026101327090989022, -0.026130618879592143, -0.026159677319333625, -0.026188502999685215, -0.026217096521906423, -0.026245458498924183, -0.026273589555211696, -0.026301490326666427, -0.026329161460487294, -0.026356603615051037, -0.026383817459787857, -0.026410803675056247, -0.02643756295201713, -0.026464095992507274, -0.02649040350891199, -0.026516486224037215, -0.026542344870980852, -0.026567980193003594, -0.026593392943399043, -0.026618583885363284, -0.026643553791863905, -0.026668303445508416, -0.026692833638412218, -0.026717145172066005, -0.026741238857202705, -0.02676511551366399, -0.026788775970266274, -0.02681222106466639, -0.02683545164322677, -0.026858468560880328, -0.026881272680994935, -0.026903864875237604, -0.026926246023438325, -0.026948417013453626, -0.026970378741029883, -0.026992132109666347, -0.027013678030477987, -0.027035017422058077, -0.02705615121034065, -0.027077080328462767, -0.027097805716626646, -0.027118328321961666, -0.027138649098386296, -0.027158769006469935, -0.02717868901329468, -0.027198410092317108, -0.027217933223229972, -0.027237259391823997, -0.02725638958984962, -0.027275324814878855, -0.027294066070167166, -0.02731261436451548, -0.027330970712132297, -0.027349136132495937, -0.027367111650216942, -0.02738489829490065, -0.02740249710100999, -0.02741990910772846, -0.027437135358823386, -0.027454176902509383, -0.027471034791312184, -0.02748771008193265, -0.02750420383511124, -0.02752051711549268, -0.027536650991491125, -0.027552606535155587, -0.027568384822035854, -0.02758398693104877, -0.027599413944345, -0.027614666947176198, -0.02762974702776273, -0.02764465527716182, -0.02765939278913627, -0.02767396066002369, -0.027688359988606286, -0.027702591875981245, -0.027716657425431664, -0.02773055774229816, -0.02774429393385103, -0.027757867109163167, -0.027771278378983515, -0.027784528855611317, -0.02779761965277101, -0.02781055188548787, -0.027823326669964343, -0.02783594512345721, -0.027848408364155485, -0.027860717511059077, -0.027872873683858306, -0.027884878002814223, -0.02789673158863976, -0.02790843556238176, -0.027919991045303894, -0.027931399158770395, -0.027942661024130774, -0.02795377776260545, -0.027964750495172244, -0.027975580342453944, -0.027986268424606733, -0.02799681586120965, -0.028007223771155033, -0.028017493272540002, -0.028027625482558924, -0.02803762151739694, -0.02804748249212458, -0.02805720952059339, -0.02806680371533267, -0.028076266187447307, -0.02808559804651673, -0.028094800400494967, -0.028103874355611812, -0.02811282101627524, -0.028121641484974837, -0.02813033686218654, -0.028138908246278446, -0.028147356733417932, -0.028155683417479854, -0.0281638893899561, -0.028171975739866226, -0.0281799435536695, -0.028187793915178037, -0.028195527905471293, -0.028203146602811813, -0.028210651082562228, -0.028218042417103604, -0.02822532167575499, -0.02823248992469444, -0.028239548226881146, -0.028246497641979063, -0.028253339226281825, -0.028260074032638968, -0.02826670311038352, -0.028273227505260994, -0.028279648259359687, -0.028285966411042394, -0.02829218299487951, -0.028298299041583454, -0.028304315577944574, -0.028310233626768412, -0.028316054206814354, -0.028321778332735734, -0.02832740701502134, -0.028332941259938363, -0.028338382069476673, -0.028343730441294724, -0.02834898736866668, -0.028354153840431138, -0.02835923084094124, -0.02836421935001622, -0.028369120342894415, -0.028373934790187766, -0.028378663657837713, -0.028383307907072622, -0.02838786849436661, -0.028392346371399903, -0.028396742485020575, -0.028401057777207868, -0.02840529318503687, -0.028409449640644742, -0.028413528071198402, -0.028417529398863647, -0.028421454540775794, -0.028425304409011764, -0.028429079910563655, -0.028432781947313794, -0.028436411416011238, -0.028439969208249753, -0.028443456210447294, -0.0284468733038269, -0.0284502213643991, -0.02845350126294576, -0.02845671386500543, -0.028459860030860068, -0.028462940615523312, -0.02846595646873018, -0.028468908434928154, -0.02847179735326983, -0.02847462405760692, -0.028477389376485706, -0.028480094133143962, -0.0284827391455093, -0.028485325226198906, -0.028487853182520742, -0.028490323816476128, -0.028492737924763763, -0.028495096298785112, -0.028497399724651255, -0.028499648983191024, -0.028501844849960677, -0.028503988095254777, -0.028506079484118565, -0.028508119776361668, -0.028510109726573144, -0.02851205008413789, -0.028513941593254374, -0.028515784992953742, -0.028517581017120208, -0.02851933039451276, -0.028521033848788204, -0.0285226920985255, -0.02852430585725134, -0.028525875833467072, -0.028527402730676846, -0.028528887247417048, -0.028530330077286954, -0.02853173190898065, -0.028533093426320155, -0.028534415308289807, -0.02853569822907179, -0.02853694285808291, -0.028538149860012515, -0.028539319894861626, -0.0285404536179832, -0.028541551680123543, -0.028542614727464877, -0.028543643401669018, -0.028544638339922126, -0.028545600174980666, -0.0285465295352183, -0.028547427044673997, -0.02854829332310107, -0.028549128986017365, -0.02854993464475643, -0.028550710906519693, -0.02855145837442965, -0.02855217764758412, -0.028552869321111278, -0.028553533986225874, -0.028554172230286255, -0.02855478463685237, -0.028555371785744653, -0.028555934253103845, -0.028556472611451687, -0.02855698742975246, -0.028557479273475392, -0.02855794870465793, -0.02855839628196979, -0.028558822560777825, -0.028559228093211684, -0.02855961342823024, -0.028559979111688807, -0.028560325686407012, -0.028560653692237467, -0.028560963666135163, -0.028561256142227417, -0.028561531651884662, -0.02856179072379177, -0.028562033884020063, -0.02856226165609992, -0.02856247456109401, -0.028562673117671092, -0.028562857842180347, -0.028563029248726342, -0.028563187849244432, -0.02856333415357673, -0.028563468669548574, -0.028563591903045398, -0.028563704358090154, -0.028563806536921112, -0.028563898940070095, -0.028563982066441118, -0.028564056413389403, -0.028564122476800763, -0.028564180751171325, -0.02856423172968758, -0.02856427590430678, -0.028564313765837512, -0.02856434580402069, -0.028564372507610677, -0.028564394364456697, -0.02856441186158444, -0.028564425485277874, -0.028564435721161217, -0.028564443054281068, -0.028564447969188677, -0.028564450950022295, -0.02856445248058972, -0.028564453044450787],
            "sampling_rate": 1000000000.0,
        },
    },
    "digital_waveforms": {
        "ON": {
            "samples": [(1, 0)],
        },
    },
    "integration_weights": {
        "constant_weights": {
            "cosine": [(1.0, 1004000)],
            "sine": [(0.0, 1004000)],
        },
    },
}

loaded_config = {
    "controllers": {
        "con1": {
            "type": "opx1000",
            "fems": {
                "5": {
                    "type": "LF",
                    "analog_outputs": {
                        "8": {
                            "offset": 0.0,
                            "delay": 0,
                            "shareable": False,
                            "filter": {
                                "feedforward": [],
                                "exponential": [],
                                "high_pass": None,
                                "exponential_dc_gain": None,
                            },
                            "crosstalk": {},
                            "sampling_rate": 1000000000.0,
                            "upsampling_mode": "mw",
                            "output_mode": "direct",
                        },
                        "7": {
                            "offset": 0.0,
                            "delay": 0,
                            "shareable": False,
                            "filter": {
                                "feedforward": [],
                                "exponential": [],
                                "high_pass": None,
                                "exponential_dc_gain": None,
                            },
                            "crosstalk": {},
                            "sampling_rate": 1000000000.0,
                            "upsampling_mode": "mw",
                            "output_mode": "direct",
                        },
                    },
                    "analog_inputs": {
                        "1": {
                            "offset": 0.0,
                            "gain_db": 0,
                            "shareable": False,
                            "sampling_rate": 1000000000.0,
                        },
                    },
                },
            },
        },
    },
    "oscillators": {},
    "elements": {
        "x_tweezer_10": {
            "digitalInputs": {},
            "digitalOutputs": {},
            "outputs": {},
            "operations": {'hold': 'zero_pulse', 'rampup': 'rampup_pulse', 'rampdown': 'rampdown_pulse', 'const': 'const_pulse'},
            "hold_offset": {
                "duration": 0,
            },
            "sticky": {
                "analog": True,
                "digital": False,
                "duration": 4,
            },
            "core": "x_tweezer_10",
            "singleInput": {
                "port": ('con1', 5, 7),
            },
            "intermediate_frequency": 107692307.0,
        },
        "x_tweezer_14": {
            "digitalInputs": {},
            "digitalOutputs": {},
            "outputs": {},
            "operations": {'hold': 'zero_pulse', 'rampup': 'rampup_pulse', 'rampdown': 'rampdown_pulse', 'const': 'const_pulse'},
            "hold_offset": {
                "duration": 0,
            },
            "sticky": {
                "analog": True,
                "digital": False,
                "duration": 4,
            },
            "core": "x_tweezer_14",
            "singleInput": {
                "port": ('con1', 5, 7),
            },
            "intermediate_frequency": 120000000.0,
        },
        "x_tweezer_8": {
            "digitalInputs": {},
            "digitalOutputs": {},
            "outputs": {},
            "operations": {'hold': 'zero_pulse', 'rampup': 'rampup_pulse', 'rampdown': 'rampdown_pulse', 'const': 'const_pulse'},
            "hold_offset": {
                "duration": 0,
            },
            "sticky": {
                "analog": True,
                "digital": False,
                "duration": 4,
            },
            "core": "x_tweezer_8",
            "singleInput": {
                "port": ('con1', 5, 7),
            },
            "intermediate_frequency": 101538461.0,
        },
        "x_tweezer_12": {
            "digitalInputs": {},
            "digitalOutputs": {},
            "outputs": {},
            "operations": {'hold': 'zero_pulse', 'rampup': 'rampup_pulse', 'rampdown': 'rampdown_pulse', 'const': 'const_pulse'},
            "hold_offset": {
                "duration": 0,
            },
            "sticky": {
                "analog": True,
                "digital": False,
                "duration": 4,
            },
            "core": "x_tweezer_12",
            "singleInput": {
                "port": ('con1', 5, 7),
            },
            "intermediate_frequency": 113846153.0,
        },
        "detector": {
            "digitalInputs": {},
            "digitalOutputs": {},
            "outputs": {
                "out1": ('con1', 5, 1),
            },
            "operations": {'readout': 'readout_zero_pulse'},
            "hold_offset": {
                "duration": 0,
            },
            "sticky": {
                "analog": False,
                "digital": False,
                "duration": 4,
            },
            "singleInput": {
                "port": ('con1', 5, 7),
            },
            "smearing": 0,
            "time_of_flight": 28,
            "intermediate_frequency": 0,
        },
        "x_tweezer_3": {
            "digitalInputs": {},
            "digitalOutputs": {},
            "outputs": {},
            "operations": {'hold': 'zero_pulse', 'rampup': 'rampup_pulse', 'rampdown': 'rampdown_pulse', 'const': 'const_pulse'},
            "hold_offset": {
                "duration": 0,
            },
            "sticky": {
                "analog": True,
                "digital": False,
                "duration": 4,
            },
            "core": "x_tweezer_3",
            "singleInput": {
                "port": ('con1', 5, 7),
            },
            "intermediate_frequency": 86153846.0,
        },
        "x_tweezer_9": {
            "digitalInputs": {},
            "digitalOutputs": {},
            "outputs": {},
            "operations": {'hold': 'zero_pulse', 'rampup': 'rampup_pulse', 'rampdown': 'rampdown_pulse', 'const': 'const_pulse'},
            "hold_offset": {
                "duration": 0,
            },
            "sticky": {
                "analog": True,
                "digital": False,
                "duration": 4,
            },
            "core": "x_tweezer_9",
            "singleInput": {
                "port": ('con1', 5, 7),
            },
            "intermediate_frequency": 104615384.0,
        },
        "y_tweezer_1": {
            "digitalInputs": {},
            "digitalOutputs": {},
            "outputs": {},
            "operations": {'hold': 'zero_pulse', 'rampup': 'rampup_pulse', 'rampdown': 'rampdown_pulse', 'const': 'const_pulse'},
            "hold_offset": {
                "duration": 0,
            },
            "sticky": {
                "analog": True,
                "digital": False,
                "duration": 4,
            },
            "core": "y_tweezer_1",
            "singleInput": {
                "port": ('con1', 5, 8),
            },
            "intermediate_frequency": 80000000.0,
        },
        "x_tweezer_5": {
            "digitalInputs": {},
            "digitalOutputs": {},
            "outputs": {},
            "operations": {'hold': 'zero_pulse', 'rampup': 'rampup_pulse', 'rampdown': 'rampdown_pulse', 'const': 'const_pulse'},
            "hold_offset": {
                "duration": 0,
            },
            "sticky": {
                "analog": True,
                "digital": False,
                "duration": 4,
            },
            "core": "x_tweezer_5",
            "singleInput": {
                "port": ('con1', 5, 7),
            },
            "intermediate_frequency": 92307692.0,
        },
        "x_tweezer_7": {
            "digitalInputs": {},
            "digitalOutputs": {},
            "outputs": {},
            "operations": {'hold': 'zero_pulse', 'rampup': 'rampup_pulse', 'rampdown': 'rampdown_pulse', 'const': 'const_pulse'},
            "hold_offset": {
                "duration": 0,
            },
            "sticky": {
                "analog": True,
                "digital": False,
                "duration": 4,
            },
            "core": "x_tweezer_7",
            "singleInput": {
                "port": ('con1', 5, 7),
            },
            "intermediate_frequency": 98461538.0,
        },
        "x_tweezer_11": {
            "digitalInputs": {},
            "digitalOutputs": {},
            "outputs": {},
            "operations": {'hold': 'zero_pulse', 'rampup': 'rampup_pulse', 'rampdown': 'rampdown_pulse', 'const': 'const_pulse'},
            "hold_offset": {
                "duration": 0,
            },
            "sticky": {
                "analog": True,
                "digital": False,
                "duration": 4,
            },
            "core": "x_tweezer_11",
            "singleInput": {
                "port": ('con1', 5, 7),
            },
            "intermediate_frequency": 110769230.0,
        },
        "x_tweezer_2": {
            "digitalInputs": {},
            "digitalOutputs": {},
            "outputs": {},
            "operations": {'hold': 'zero_pulse', 'rampup': 'rampup_pulse', 'rampdown': 'rampdown_pulse', 'const': 'const_pulse'},
            "hold_offset": {
                "duration": 0,
            },
            "sticky": {
                "analog": True,
                "digital": False,
                "duration": 4,
            },
            "core": "x_tweezer_2",
            "singleInput": {
                "port": ('con1', 5, 7),
            },
            "intermediate_frequency": 83076923.0,
        },
        "x_tweezer_13": {
            "digitalInputs": {},
            "digitalOutputs": {},
            "outputs": {},
            "operations": {'hold': 'zero_pulse', 'rampup': 'rampup_pulse', 'rampdown': 'rampdown_pulse', 'const': 'const_pulse'},
            "hold_offset": {
                "duration": 0,
            },
            "sticky": {
                "analog": True,
                "digital": False,
                "duration": 4,
            },
            "core": "x_tweezer_13",
            "singleInput": {
                "port": ('con1', 5, 7),
            },
            "intermediate_frequency": 116923076.0,
        },
        "x_tweezer_4": {
            "digitalInputs": {},
            "digitalOutputs": {},
            "outputs": {},
            "operations": {'hold': 'zero_pulse', 'rampup': 'rampup_pulse', 'rampdown': 'rampdown_pulse', 'const': 'const_pulse'},
            "hold_offset": {
                "duration": 0,
            },
            "sticky": {
                "analog": True,
                "digital": False,
                "duration": 4,
            },
            "core": "x_tweezer_4",
            "singleInput": {
                "port": ('con1', 5, 7),
            },
            "intermediate_frequency": 89230769.0,
        },
        "x_tweezer_6": {
            "digitalInputs": {},
            "digitalOutputs": {},
            "outputs": {},
            "operations": {'hold': 'zero_pulse', 'rampup': 'rampup_pulse', 'rampdown': 'rampdown_pulse', 'const': 'const_pulse'},
            "hold_offset": {
                "duration": 0,
            },
            "sticky": {
                "analog": True,
                "digital": False,
                "duration": 4,
            },
            "core": "x_tweezer_6",
            "singleInput": {
                "port": ('con1', 5, 7),
            },
            "intermediate_frequency": 95384615.0,
        },
        "x_tweezer_1": {
            "digitalInputs": {},
            "digitalOutputs": {},
            "outputs": {},
            "operations": {'hold': 'zero_pulse', 'rampup': 'rampup_pulse', 'rampdown': 'rampdown_pulse', 'const': 'const_pulse'},
            "hold_offset": {
                "duration": 0,
            },
            "sticky": {
                "analog": True,
                "digital": False,
                "duration": 4,
            },
            "core": "x_tweezer_1",
            "singleInput": {
                "port": ('con1', 5, 7),
            },
            "intermediate_frequency": 80000000.0,
        },
    },
    "pulses": {
        "const_pulse": {
            "length": 1000,
            "waveforms": {'single': 'const_wf'},
            "integration_weights": {},
            "operation": "control",
        },
        "rampdown_pulse": {
            "length": 1000,
            "waveforms": {'single': 'rampdown_wf'},
            "integration_weights": {},
            "operation": "control",
        },
        "zero_pulse": {
            "length": 1000,
            "waveforms": {'single': 'zero_wf'},
            "integration_weights": {},
            "operation": "control",
        },
        "rampup_pulse": {
            "length": 1000,
            "waveforms": {'single': 'rampup_wf'},
            "integration_weights": {},
            "operation": "control",
        },
        "readout_zero_pulse": {
            "length": 1004000,
            "waveforms": {'single': 'zero_wf'},
            "integration_weights": {'constant': 'constant_weights'},
            "operation": "measurement",
            "digital_marker": "ON",
        },
    },
    "waveforms": {
        "const_wf": {
            "type": "constant",
            "sample": 0.028564453125,
        },
        "rampup_wf": {
            "type": "arbitrary",
            "samples": [0.0, 8.054921820450598e-11, 6.444102808002702e-10, 2.1749777038497308e-09, 5.155811327497665e-09, 1.0070718929679587e-08, 1.740383878172955e-08, 2.7639722127082575e-08, 4.1263415562662745e-08, 5.876054330527479e-08, 8.061738932247566e-08, 1.0732097930837483e-07, 1.3935916248721873e-07, 1.772206932232104e-07, 2.2139531241875705e-07, 2.7237382868136184e-07, 3.3064819924070854e-07, 3.967116105972145e-07, 4.7105855888049704e-07, 5.541849299033963e-07, 6.465880788875831e-07, 7.487669098466552e-07, 8.612219546033584e-07, 9.844554514266362e-07, 1.118971423266595e-06, 1.2652757555702262e-06, 1.4238762736591323e-06, 1.5952828196514029e-06, 1.7800073289075753e-06, 1.9785639059848213e-06, 2.19146890007959e-06, 2.4192409799395067e-06, 2.6624012082309447e-06, 2.921473115338769e-06, 3.196982772583153e-06, 3.4894588648380375e-06, 3.7994327625279163e-06, 4.127438592992523e-06, 4.474013311193619e-06, 4.839696769756137e-06, 5.2250317883173075e-06, 5.630564222174812e-06, 6.056843030208314e-06, 6.504420342069926e-06, 6.973851524611942e-06, 7.465695247544308e-06, 7.980513548310847e-06, 8.518871896150085e-06, 9.08133925534433e-06, 9.668488147627712e-06, 1.0280894713742635e-05, 1.0919138774127786e-05, 1.1583803888724872e-05, 1.2275477415881649e-05, 1.2994750570342692e-05, 1.3742218480312877e-05, 1.4518480243572278e-05, 1.53241389826352e-05, 1.615980189893013e-05, 1.7026080326001102e-05, 1.7923589781693163e-05, 1.885295001933305e-05, 1.981478507787315e-05, 2.080972333098782e-05, 2.1838397535122486e-05, 2.2901444876458802e-05, 2.3999507016803276e-05, 2.513323013837587e-05, 2.630326498748611e-05, 2.7510266917090277e-05, 2.875489592820735e-05, 3.00378167101922e-05, 3.13596986798464e-05, 3.2721216019356287e-05, 3.4123047713049107e-05, 3.5565877582954144e-05, 3.705039432315594e-05, 3.857729153293282e-05, 4.014726774866489e-05, 4.176102647450398e-05, 4.3419276211796144e-05, 4.5122730487243156e-05, 4.687210787979308e-05, 4.866813204625475e-05, 5.051153174562559e-05, 5.240304086211275e-05, 5.434339842685576e-05, 5.633334863833386e-05, 5.8373640881439536e-05, 6.0465029745227506e-05, 6.260827503932238e-05, 6.480414180897308e-05, 6.705340034875019e-05, 6.935682621488803e-05, 7.171520023624001e-05, 7.412930852387262e-05, 7.659994247926027e-05, 7.912789880109731e-05, 8.171397949070444e-05, 8.43589918560407e-05, 8.706374851429786e-05, 8.982906739307994e-05, 9.265577173016568e-05, 9.554469007184562e-05, 9.849665626982265e-05, 0.00010151250947668594, 0.00010459309413993517, 0.00010773925999457175, 0.00011095186205423917, 0.00011423176060090521, 0.00011757982117310316, 0.00012099691455270622, 0.00012448391675024619, 0.000128041708988763, 0.00013167117768620639, 0.00013537321443634769, 0.00013914871598824188, 0.00014299858422420978, 0.00014692372613635369, 0.00015092505380159802, 0.00015500348435525753, 0.0001591599399631333, 0.00016339534779213444, 0.00016771063997942504, 0.0001721067536001009, 0.00017658463063338932, 0.00018114521792738134, 0.00018578946716228887, 0.00019051833481223646, 0.00019533278210558515, 0.00020023377498378149, 0.00020522228405875836, 0.00021029928456886302, 0.00021546575633332594, 0.00022072268370528043, 0.00022607105552332639, 0.00023151186506164179, 0.00023704610997865453, 0.0002426747922642685, 0.00024839891818565044, 0.0002542194982315889, 0.00026013754705542165, 0.00026615408341654353, 0.0002722701301204875, 0.0002784867139576007, 0.00028480486564031533, 0.00029122561973900875, 0.0002977500146164808, 0.00030437909236103345, 0.00031111389871817184, 0.00031795548302093686, 0.00032490489811885814, 0.0003319632003055587, 0.0003391314492450027, 0.00034641070789639955, 0.00035380204243776924, 0.00036130652218818797, 0.0003689252195287054, 0.00037665920982196205, 0.0003845095713304976, 0.00039247738513377157, 0.00040056373504390513, 0.00040876970752014324, 0.0004170963915820689, 0.0004255448787215508, 0.0004341162628134616, 0.00044281164002515856, 0.0004516321087247588, 0.0004605787693881836, 0.00046965272450503575, 0.00047885507848326734, 0.00048818693755269346, 0.0004976494096673321, 0.0005072436044066103, 0.0005169706328754192, 0.000526831607603061, 0.0005368276424410803, 0.0005469598524599972, 0.0005572293538449646, 0.0005676372637903511, 0.0005781847003932656, 0.0005888727825460547, 0.0005997026298277568, 0.0006106753623945538, 0.0006217921008692228, 0.0006330539662296042, 0.0006444620796961031, 0.0006560175626182357, 0.000667721536360245, 0.0006795751221857807, 0.0006915794411416946, 0.0007037356139409233, 0.0007160447608445155, 0.0007285080015427917, 0.0007411264550356636, 0.0007539012395121357, 0.0007668334722289892, 0.0007799242693886852, 0.0007931747460164878, 0.0008065860158368359, 0.0008201591911489708, 0.0008338953827018461, 0.0008477956995683359, 0.0008618612490187564, 0.0008760931363937124, 0.0008904924649763112, 0.0009050603358637315, 0.0009197978478381813, 0.00093470609723727, 0.0009497861778238006, 0.000965039180655, 0.0009804661939512268, 0.0009960683029641476, 0.0010118465898444143, 0.0010278021335088762, 0.0010439360095073188, 0.0010602492898887615, 0.0010767430430673479, 0.0010934183336878183, 0.001110276222490614, 0.001127317766176616, 0.0011445440172715383, 0.0011619560239900118, 0.0011795548300993508, 0.0011973414747830612, 0.0012153169925040645, 0.0012334824128677046, 0.0012518387604845238, 0.0012703870548328377, 0.001289128310121147, 0.0013080635351503795, 0.0013271937331760053, 0.001346519901770028, 0.0013660430326828937, 0.0013857641117053174, 0.0014056841185300652, 0.0014258040266137038, 0.0014461248030383357, 0.0014666474083733557, 0.0014873727965372314, 0.0015083019146593492, 0.0015294357029419234, 0.001550775094522012, 0.0015723210153336506, 0.0015940743839701174, 0.0016160361115463734, 0.0016382071015616751, 0.0016605882497623934, 0.0016831804440050632, 0.0017059845641196726, 0.00172900148177323, 0.0017522320603336106, 0.001775677154733725, 0.0017993376113360114, 0.001823214267797292, 0.0018473079529339937, 0.0018716194865877791, 0.0018961496794915823, 0.0019208993331360953, 0.0019458692396367141, 0.001971060181600958, 0.001996472931996406, 0.002022108254019148, 0.002047966900962787, 0.0020740496160880067, 0.0021003571324927266, 0.0021268901729828696, 0.0021536494499437547, 0.0021806356652121434, 0.0022078495099489624, 0.002235291664512707, 0.002262962798333572, 0.0022908635697883035, 0.002318994626075816, 0.0023473566030935756, 0.002375950125314785, 0.002404775805666379, 0.002433834245407857, 0.0024631260340109763, 0.0024926517490403122, 0.00252241195603472, 0.00255240720838971, 0.0025826380472407594, 0.00261310500134758, 0.0026438085869793537, 0.0026747493078009667, 0.00270592765476026, 0.0027373441059763003, 0.0027689991266287156, 0.0028008931688480896, 0.0028330266716074513, 0.0028654000606148666, 0.0028980137482071625, 0.002930868133244786, 0.0029639636010078316, 0.0029973005230932476, 0.0030308792573132412, 0.003064700147594896, 0.003098763523881022, 0.003133069702032269, 0.0031676189837304856, 0.0032024116563833865, 0.003237447993030504, 0.003272728252250468, 0.003308252678069622, 0.0033440214998719845, 0.003380034932310579, 0.00341629317522016, 0.0034527964135313196, 0.003489544817186031, 0.003526538541054602, 0.0035637777248540927, 0.0036012624930681896, 0.003638992954868545, 0.0036769692040376314, 0.003715191318893075, 0.0037536593622135316, 0.003792373381166084, 0.0038313334072351945, 0.0038705394561532147, 0.003909991527832473, 0.003949689606298954, 0.003989633659627576, 0.004029823639879083, 0.00407025948303857, 0.004110941108955639, 0.004151868421286219, 0.004193041307436039, 0.004234459638505784, 0.004276123269237936, 0.004318032037965315, 0.004360185766561327, 0.00440258426039194, 0.0044452273082693766, 0.0044881146824075685, 0.004531246138379347, 0.0045746214150754, 0.004618240234664999, 0.004662102302558517, 0.004706207307371707, 0.00475055492089183, 0.004795144798045534, 0.0048399765768685835, 0.004885049878477405, 0.0049303643070424605, 0.004975919449763473, 0.005021714876846464, 0.005067750141482703, 0.0051140247798294475, 0.0051605383109926154, 0.005207290237011293, 0.005254280042844121, 0.005301507196357588, 0.005348971148316205, 0.005396671332374562, 0.00544460716507131, 0.00549277804582503, 0.005541183356932018, 0.005589822463565992, 0.005638694713779708, 0.005687799438508495, 0.005737135951575727, 0.0057867035497002235, 0.005836501512505557, 0.00588652910253133, 0.005936785565246373, 0.005987270129063853, 0.0060379820053583794, 0.006088920388485, 0.0061400844558001585, 0.0061914733676846035, 0.006243086267568234, 0.006294922281956868, 0.006346980520461005, 0.006399260075826485, 0.006451760023967106, 0.0065044794239992034, 0.006557417318278142, 0.006610572732436766, 0.006663944675425781, 0.006717532139556083, 0.006771334100542998, 0.00682534951755249, 0.0068795773332492646, 0.006934016473846815, 0.006988665849159394, 0.007043524352655897, 0.007098590861515666, 0.0071538642366862, 0.007209343322942787, 0.0072650269489500105, 0.007320913927325192, 0.007377003054703687, 0.007433293111806102, 0.0074897828635073615, 0.007546471058907683, 0.007603356431405379, 0.007660437698771569, 0.007717713563226723, 0.007775182711519029, 0.007832843815004653, 0.007890695529729801, 0.007948736496514593, 0.008006965341038794, 0.008065380673929328, 0.008123981090849577, 0.008182765172590515, 0.008241731485163587, 0.008300878579895367, 0.008360204993524007, 0.008419709248297382, 0.00847938985207303, 0.008539245298419809, 0.008599274066721264, 0.008659474622280703, 0.008719845416427998, 0.008780384886628037, 0.008841091456590873, 0.008901963536383548, 0.008962999522543535, 0.009024197798193844, 0.009085556733159746, 0.009147074684087117, 0.00920874999456236, 0.009270580995233956, 0.009332566003935531, 0.009394703325810539, 0.009456991253438442, 0.009519428066962456, 0.009582012034218795, 0.009644741410867413, 0.00970761444052425, 0.009770629354894924, 0.009833784373909905, 0.009897077705861112, 0.00996050754753993, 0.01002407208437665, 0.010087769490581298, 0.010151597929285817, 0.010215555552687643, 0.010279640502194601, 0.010343850908571107, 0.010408184892085736, 0.010472640562660004, 0.010537216020018489, 0.01060190935384016, 0.010666718643910979, 0.010731641960277663, 0.01079667736340274, 0.010861822904320681, 0.010927076624795258, 0.010992436557478051, 0.011057900726068031, 0.01112346714547229, 0.01118913382196784, 0.011254898753364483, 0.011320759929168712, 0.011386715330748674, 0.011452762931500101, 0.01151890069701324, 0.011585126585240768, 0.01165143854666662, 0.011717834524475763, 0.011784312454724877, 0.011850870266513915, 0.011917505882158487, 0.011984217217363174, 0.01205100218139557, 0.012117858677261173, 0.012184784601879032, 0.012251777846258183, 0.012318836295674759, 0.012385957829849869, 0.012453140323128158, 0.012520381644656974, 0.01258767965856629, 0.012655032224149135, 0.012722437196042718, 0.012789892424410065, 0.012857395755122273, 0.012924945029941213, 0.012992538086702858, 0.013060172759500997, 0.013127846878871457, 0.013195558271976791, 0.013263304762791342, 0.013331084172286721, 0.013398894318617672, 0.01346673301730828, 0.013534598081438481, 0.01360248732183093, 0.013670398547238097, 0.013738329564529646, 0.013806278178880058, 0.013874242193956443, 0.01394221941210655, 0.014010207634546943, 0.014078204661551325, 0.01414620829263894, 0.014214216326763153, 0.0142822265625, 0.014350236798236844, 0.014418244832361059, 0.01448624846344868, 0.014554245490453055, 0.01462223371289345, 0.014690210931043557, 0.01475817494611994, 0.014826123560470356, 0.014894054577761903, 0.01496196580316907, 0.015029855043561517, 0.01509772010769172, 0.015165558806382326, 0.015233368952713277, 0.01530114836220866, 0.015368894853023207, 0.015436606246128541, 0.015504280365499005, 0.01557191503829714, 0.015639508095058784, 0.01570705736987773, 0.01577456070058993, 0.01584201592895728, 0.015909420900850867, 0.01597677346643371, 0.016044071480343022, 0.016111312801871842, 0.016178495295150128, 0.01624561682932524, 0.01631267527874182, 0.016379668523120963, 0.016446594447738827, 0.01651345094360443, 0.016580235907636826, 0.01664694724284151, 0.01671358285848609, 0.016780140670275123, 0.01684661860052424, 0.016913014578333385, 0.016979326539759233, 0.01704555242798676, 0.017111690193499902, 0.017177737794251326, 0.01724369319583129, 0.01730955437163552, 0.017375319303032162, 0.01744098597952771, 0.01750655239893197, 0.017572016567521945, 0.017637376500204742, 0.017702630220679322, 0.01776777576159726, 0.017832811164722333, 0.017897734481089028, 0.017962543771159842, 0.018027237104981515, 0.01809181256234, 0.018156268232914264, 0.01822060221642889, 0.018284812622805402, 0.018348897572312357, 0.018412855195714183, 0.018476683634418702, 0.018540381040623347, 0.01860394557746007, 0.018667375419138887, 0.018730668751090092, 0.018793823770105075, 0.01885683868447575, 0.018919711714132585, 0.0189824410907812, 0.019045025058037544, 0.019107461871561558, 0.019169749799189457, 0.019231887121064464, 0.019293872129766042, 0.019355703130437638, 0.01941737844091288, 0.01947889639184025, 0.019540255326806154, 0.019601453602456465, 0.01966248958861645, 0.019723361668409125, 0.019784068238371966, 0.019844607708572003, 0.019904978502719294, 0.019965179058278736, 0.02002520782658019, 0.020085063272926966, 0.02014474387670262, 0.02020424813147599, 0.020263574545104628, 0.02032272163983641, 0.020381687952409484, 0.02044047203415042, 0.020499072451070674, 0.0205574877839612, 0.02061571662848541, 0.020673757595270202, 0.020731609309995343, 0.02078927041348097, 0.020846739561773277, 0.020904015426228426, 0.02096109669359462, 0.021017982066092317, 0.021074670261492637, 0.021131160013193893, 0.021187450070296307, 0.02124353919767481, 0.02129942617604999, 0.021355109802057216, 0.0214105888883138, 0.021465862263484334, 0.021520928772344104, 0.021575787275840603, 0.021630436651153183, 0.021684875791750734, 0.021739103607447508, 0.021793119024457002, 0.021846920985443916, 0.021900508449574217, 0.021953880392563234, 0.022007035806721857, 0.022059973701000796, 0.022112693101032893, 0.022165193049173512, 0.022217472604538994, 0.02226953084304313, 0.02232136685743177, 0.022372979757315396, 0.02242436866919984, 0.022475532736515, 0.02252647111964162, 0.022577182995936144, 0.022627667559753626, 0.022677924022468664, 0.02272795161249444, 0.022777749575299776, 0.02282731717342427, 0.022876653686491506, 0.02292575841122029, 0.022974630661434004, 0.02302326976806798, 0.02307167507917497, 0.02311984595992869, 0.023167781792625436, 0.023215481976683792, 0.02326294592864241, 0.02331017308215588, 0.023357162887988708, 0.02340391481400738, 0.023450428345170554, 0.0234967029835173, 0.023542738248153533, 0.023588533675236528, 0.023634088817957536, 0.023679403246522596, 0.02372447654813142, 0.02376930832695447, 0.02381389820410817, 0.02385824581762829, 0.023902350822441486, 0.023946212890334998, 0.023989831709924605, 0.024033206986620658, 0.024076338442592434, 0.02411922581673062, 0.02416186886460806, 0.02420426735843867, 0.024246421087034686, 0.024288329855762063, 0.024329993486494218, 0.02437141181756396, 0.02441258470371378, 0.02445351201604436, 0.02449419364196143, 0.024534629485120918, 0.024574819465372426, 0.024614763518701045, 0.02465446159716753, 0.024693913668846785, 0.024733119717764804, 0.024772079743833917, 0.02481079376278647, 0.024849261806106925, 0.02488748392096237, 0.024925460170131454, 0.024963190631931805, 0.025000675400145906, 0.025037914583945397, 0.02507490830781397, 0.02511165671146868, 0.025148159949779838, 0.02518441819268942, 0.025220431625128013, 0.025256200446930374, 0.02529172487274953, 0.025327005131969494, 0.025362041468616613, 0.025396834141269514, 0.02543138342296773, 0.025465689601118977, 0.025499752977405105, 0.025533573867686756, 0.02556715260190675, 0.025600489523992166, 0.025633584991755214, 0.02566643937679284, 0.025699053064385132, 0.025731426453392547, 0.025763559956151906, 0.025795453998371284, 0.025827109019023697, 0.025858525470239736, 0.02588970381719903, 0.025920644538020645, 0.025951348123652417, 0.02598181507775924, 0.02601204591661029, 0.02604204116896528, 0.026071801375959686, 0.026101327090989022, 0.026130618879592143, 0.026159677319333625, 0.026188502999685215, 0.026217096521906423, 0.026245458498924183, 0.026273589555211696, 0.026301490326666427, 0.026329161460487294, 0.026356603615051037, 0.026383817459787857, 0.026410803675056247, 0.02643756295201713, 0.026464095992507274, 0.02649040350891199, 0.026516486224037215, 0.026542344870980852, 0.026567980193003594, 0.026593392943399043, 0.026618583885363284, 0.026643553791863905, 0.026668303445508416, 0.026692833638412218, 0.026717145172066005, 0.026741238857202705, 0.02676511551366399, 0.026788775970266274, 0.02681222106466639, 0.02683545164322677, 0.026858468560880328, 0.026881272680994935, 0.026903864875237604, 0.026926246023438325, 0.026948417013453626, 0.026970378741029883, 0.026992132109666347, 0.027013678030477987, 0.027035017422058077, 0.02705615121034065, 0.027077080328462767, 0.027097805716626646, 0.027118328321961666, 0.027138649098386296, 0.027158769006469935, 0.02717868901329468, 0.027198410092317108, 0.027217933223229972, 0.027237259391823997, 0.02725638958984962, 0.027275324814878855, 0.027294066070167166, 0.02731261436451548, 0.027330970712132297, 0.027349136132495937, 0.027367111650216942, 0.02738489829490065, 0.02740249710100999, 0.02741990910772846, 0.027437135358823386, 0.027454176902509383, 0.027471034791312184, 0.02748771008193265, 0.02750420383511124, 0.02752051711549268, 0.027536650991491125, 0.027552606535155587, 0.027568384822035854, 0.02758398693104877, 0.027599413944345, 0.027614666947176198, 0.02762974702776273, 0.02764465527716182, 0.02765939278913627, 0.02767396066002369, 0.027688359988606286, 0.027702591875981245, 0.027716657425431664, 0.02773055774229816, 0.02774429393385103, 0.027757867109163167, 0.027771278378983515, 0.027784528855611317, 0.02779761965277101, 0.02781055188548787, 0.027823326669964343, 0.02783594512345721, 0.027848408364155485, 0.027860717511059077, 0.027872873683858306, 0.027884878002814223, 0.02789673158863976, 0.02790843556238176, 0.027919991045303894, 0.027931399158770395, 0.027942661024130774, 0.02795377776260545, 0.027964750495172244, 0.027975580342453944, 0.027986268424606733, 0.02799681586120965, 0.028007223771155033, 0.028017493272540002, 0.028027625482558924, 0.02803762151739694, 0.02804748249212458, 0.02805720952059339, 0.02806680371533267, 0.028076266187447307, 0.02808559804651673, 0.028094800400494967, 0.028103874355611812, 0.02811282101627524, 0.028121641484974837, 0.02813033686218654, 0.028138908246278446, 0.028147356733417932, 0.028155683417479854, 0.0281638893899561, 0.028171975739866226, 0.0281799435536695, 0.028187793915178037, 0.028195527905471293, 0.028203146602811813, 0.028210651082562228, 0.028218042417103604, 0.02822532167575499, 0.02823248992469444, 0.028239548226881146, 0.028246497641979063, 0.028253339226281825, 0.028260074032638968, 0.02826670311038352, 0.028273227505260994, 0.028279648259359687, 0.028285966411042394, 0.02829218299487951, 0.028298299041583454, 0.028304315577944574, 0.028310233626768412, 0.028316054206814354, 0.028321778332735734, 0.02832740701502134, 0.028332941259938363, 0.028338382069476673, 0.028343730441294724, 0.02834898736866668, 0.028354153840431138, 0.02835923084094124, 0.02836421935001622, 0.028369120342894415, 0.028373934790187766, 0.028378663657837713, 0.028383307907072622, 0.02838786849436661, 0.028392346371399903, 0.028396742485020575, 0.028401057777207868, 0.02840529318503687, 0.028409449640644742, 0.028413528071198402, 0.028417529398863647, 0.028421454540775794, 0.028425304409011764, 0.028429079910563655, 0.028432781947313794, 0.028436411416011238, 0.028439969208249753, 0.028443456210447294, 0.0284468733038269, 0.0284502213643991, 0.02845350126294576, 0.02845671386500543, 0.028459860030860068, 0.028462940615523312, 0.02846595646873018, 0.028468908434928154, 0.02847179735326983, 0.02847462405760692, 0.028477389376485706, 0.028480094133143962, 0.0284827391455093, 0.028485325226198906, 0.028487853182520742, 0.028490323816476128, 0.028492737924763763, 0.028495096298785112, 0.028497399724651255, 0.028499648983191024, 0.028501844849960677, 0.028503988095254777, 0.028506079484118565, 0.028508119776361668, 0.028510109726573144, 0.02851205008413789, 0.028513941593254374, 0.028515784992953742, 0.028517581017120208, 0.02851933039451276, 0.028521033848788204, 0.0285226920985255, 0.02852430585725134, 0.028525875833467072, 0.028527402730676846, 0.028528887247417048, 0.028530330077286954, 0.02853173190898065, 0.028533093426320155, 0.028534415308289807, 0.02853569822907179, 0.02853694285808291, 0.028538149860012515, 0.028539319894861626, 0.0285404536179832, 0.028541551680123543, 0.028542614727464877, 0.028543643401669018, 0.028544638339922126, 0.028545600174980666, 0.0285465295352183, 0.028547427044673997, 0.02854829332310107, 0.028549128986017365, 0.02854993464475643, 0.028550710906519693, 0.02855145837442965, 0.02855217764758412, 0.028552869321111278, 0.028553533986225874, 0.028554172230286255, 0.02855478463685237, 0.028555371785744653, 0.028555934253103845, 0.028556472611451687, 0.02855698742975246, 0.028557479273475392, 0.02855794870465793, 0.02855839628196979, 0.028558822560777825, 0.028559228093211684, 0.02855961342823024, 0.028559979111688807, 0.028560325686407012, 0.028560653692237467, 0.028560963666135163, 0.028561256142227417, 0.028561531651884662, 0.02856179072379177, 0.028562033884020063, 0.02856226165609992, 0.02856247456109401, 0.028562673117671092, 0.028562857842180347, 0.028563029248726342, 0.028563187849244432, 0.02856333415357673, 0.028563468669548574, 0.028563591903045398, 0.028563704358090154, 0.028563806536921112, 0.028563898940070095, 0.028563982066441118, 0.028564056413389403, 0.028564122476800763, 0.028564180751171325, 0.02856423172968758, 0.02856427590430678, 0.028564313765837512, 0.02856434580402069, 0.028564372507610677, 0.028564394364456697, 0.02856441186158444, 0.028564425485277874, 0.028564435721161217, 0.028564443054281068, 0.028564447969188677, 0.028564450950022295, 0.02856445248058972, 0.028564453044450787],
            "is_overridable": False,
            "sampling_rate": 1000000000.0,
        },
        "rampdown_wf": {
            "type": "arbitrary",
            "samples": [0.0, -8.054921820450598e-11, -6.444102808002702e-10, -2.1749777038497308e-09, -5.155811327497665e-09, -1.0070718929679587e-08, -1.740383878172955e-08, -2.7639722127082575e-08, -4.1263415562662745e-08, -5.876054330527479e-08, -8.061738932247566e-08, -1.0732097930837483e-07, -1.3935916248721873e-07, -1.772206932232104e-07, -2.2139531241875705e-07, -2.7237382868136184e-07, -3.3064819924070854e-07, -3.967116105972145e-07, -4.7105855888049704e-07, -5.541849299033963e-07, -6.465880788875831e-07, -7.487669098466552e-07, -8.612219546033584e-07, -9.844554514266362e-07, -1.118971423266595e-06, -1.2652757555702262e-06, -1.4238762736591323e-06, -1.5952828196514029e-06, -1.7800073289075753e-06, -1.9785639059848213e-06, -2.19146890007959e-06, -2.4192409799395067e-06, -2.6624012082309447e-06, -2.921473115338769e-06, -3.196982772583153e-06, -3.4894588648380375e-06, -3.7994327625279163e-06, -4.127438592992523e-06, -4.474013311193619e-06, -4.839696769756137e-06, -5.2250317883173075e-06, -5.630564222174812e-06, -6.056843030208314e-06, -6.504420342069926e-06, -6.973851524611942e-06, -7.465695247544308e-06, -7.980513548310847e-06, -8.518871896150085e-06, -9.08133925534433e-06, -9.668488147627712e-06, -1.0280894713742635e-05, -1.0919138774127786e-05, -1.1583803888724872e-05, -1.2275477415881649e-05, -1.2994750570342692e-05, -1.3742218480312877e-05, -1.4518480243572278e-05, -1.53241389826352e-05, -1.615980189893013e-05, -1.7026080326001102e-05, -1.7923589781693163e-05, -1.885295001933305e-05, -1.981478507787315e-05, -2.080972333098782e-05, -2.1838397535122486e-05, -2.2901444876458802e-05, -2.3999507016803276e-05, -2.513323013837587e-05, -2.630326498748611e-05, -2.7510266917090277e-05, -2.875489592820735e-05, -3.00378167101922e-05, -3.13596986798464e-05, -3.2721216019356287e-05, -3.4123047713049107e-05, -3.5565877582954144e-05, -3.705039432315594e-05, -3.857729153293282e-05, -4.014726774866489e-05, -4.176102647450398e-05, -4.3419276211796144e-05, -4.5122730487243156e-05, -4.687210787979308e-05, -4.866813204625475e-05, -5.051153174562559e-05, -5.240304086211275e-05, -5.434339842685576e-05, -5.633334863833386e-05, -5.8373640881439536e-05, -6.0465029745227506e-05, -6.260827503932238e-05, -6.480414180897308e-05, -6.705340034875019e-05, -6.935682621488803e-05, -7.171520023624001e-05, -7.412930852387262e-05, -7.659994247926027e-05, -7.912789880109731e-05, -8.171397949070444e-05, -8.43589918560407e-05, -8.706374851429786e-05, -8.982906739307994e-05, -9.265577173016568e-05, -9.554469007184562e-05, -9.849665626982265e-05, -0.00010151250947668594, -0.00010459309413993517, -0.00010773925999457175, -0.00011095186205423917, -0.00011423176060090521, -0.00011757982117310316, -0.00012099691455270622, -0.00012448391675024619, -0.000128041708988763, -0.00013167117768620639, -0.00013537321443634769, -0.00013914871598824188, -0.00014299858422420978, -0.00014692372613635369, -0.00015092505380159802, -0.00015500348435525753, -0.0001591599399631333, -0.00016339534779213444, -0.00016771063997942504, -0.0001721067536001009, -0.00017658463063338932, -0.00018114521792738134, -0.00018578946716228887, -0.00019051833481223646, -0.00019533278210558515, -0.00020023377498378149, -0.00020522228405875836, -0.00021029928456886302, -0.00021546575633332594, -0.00022072268370528043, -0.00022607105552332639, -0.00023151186506164179, -0.00023704610997865453, -0.0002426747922642685, -0.00024839891818565044, -0.0002542194982315889, -0.00026013754705542165, -0.00026615408341654353, -0.0002722701301204875, -0.0002784867139576007, -0.00028480486564031533, -0.00029122561973900875, -0.0002977500146164808, -0.00030437909236103345, -0.00031111389871817184, -0.00031795548302093686, -0.00032490489811885814, -0.0003319632003055587, -0.0003391314492450027, -0.00034641070789639955, -0.00035380204243776924, -0.00036130652218818797, -0.0003689252195287054, -0.00037665920982196205, -0.0003845095713304976, -0.00039247738513377157, -0.00040056373504390513, -0.00040876970752014324, -0.0004170963915820689, -0.0004255448787215508, -0.0004341162628134616, -0.00044281164002515856, -0.0004516321087247588, -0.0004605787693881836, -0.00046965272450503575, -0.00047885507848326734, -0.00048818693755269346, -0.0004976494096673321, -0.0005072436044066103, -0.0005169706328754192, -0.000526831607603061, -0.0005368276424410803, -0.0005469598524599972, -0.0005572293538449646, -0.0005676372637903511, -0.0005781847003932656, -0.0005888727825460547, -0.0005997026298277568, -0.0006106753623945538, -0.0006217921008692228, -0.0006330539662296042, -0.0006444620796961031, -0.0006560175626182357, -0.000667721536360245, -0.0006795751221857807, -0.0006915794411416946, -0.0007037356139409233, -0.0007160447608445155, -0.0007285080015427917, -0.0007411264550356636, -0.0007539012395121357, -0.0007668334722289892, -0.0007799242693886852, -0.0007931747460164878, -0.0008065860158368359, -0.0008201591911489708, -0.0008338953827018461, -0.0008477956995683359, -0.0008618612490187564, -0.0008760931363937124, -0.0008904924649763112, -0.0009050603358637315, -0.0009197978478381813, -0.00093470609723727, -0.0009497861778238006, -0.000965039180655, -0.0009804661939512268, -0.0009960683029641476, -0.0010118465898444143, -0.0010278021335088762, -0.0010439360095073188, -0.0010602492898887615, -0.0010767430430673479, -0.0010934183336878183, -0.001110276222490614, -0.001127317766176616, -0.0011445440172715383, -0.0011619560239900118, -0.0011795548300993508, -0.0011973414747830612, -0.0012153169925040645, -0.0012334824128677046, -0.0012518387604845238, -0.0012703870548328377, -0.001289128310121147, -0.0013080635351503795, -0.0013271937331760053, -0.001346519901770028, -0.0013660430326828937, -0.0013857641117053174, -0.0014056841185300652, -0.0014258040266137038, -0.0014461248030383357, -0.0014666474083733557, -0.0014873727965372314, -0.0015083019146593492, -0.0015294357029419234, -0.001550775094522012, -0.0015723210153336506, -0.0015940743839701174, -0.0016160361115463734, -0.0016382071015616751, -0.0016605882497623934, -0.0016831804440050632, -0.0017059845641196726, -0.00172900148177323, -0.0017522320603336106, -0.001775677154733725, -0.0017993376113360114, -0.001823214267797292, -0.0018473079529339937, -0.0018716194865877791, -0.0018961496794915823, -0.0019208993331360953, -0.0019458692396367141, -0.001971060181600958, -0.001996472931996406, -0.002022108254019148, -0.002047966900962787, -0.0020740496160880067, -0.0021003571324927266, -0.0021268901729828696, -0.0021536494499437547, -0.0021806356652121434, -0.0022078495099489624, -0.002235291664512707, -0.002262962798333572, -0.0022908635697883035, -0.002318994626075816, -0.0023473566030935756, -0.002375950125314785, -0.002404775805666379, -0.002433834245407857, -0.0024631260340109763, -0.0024926517490403122, -0.00252241195603472, -0.00255240720838971, -0.0025826380472407594, -0.00261310500134758, -0.0026438085869793537, -0.0026747493078009667, -0.00270592765476026, -0.0027373441059763003, -0.0027689991266287156, -0.0028008931688480896, -0.0028330266716074513, -0.0028654000606148666, -0.0028980137482071625, -0.002930868133244786, -0.0029639636010078316, -0.0029973005230932476, -0.0030308792573132412, -0.003064700147594896, -0.003098763523881022, -0.003133069702032269, -0.0031676189837304856, -0.0032024116563833865, -0.003237447993030504, -0.003272728252250468, -0.003308252678069622, -0.0033440214998719845, -0.003380034932310579, -0.00341629317522016, -0.0034527964135313196, -0.003489544817186031, -0.003526538541054602, -0.0035637777248540927, -0.0036012624930681896, -0.003638992954868545, -0.0036769692040376314, -0.003715191318893075, -0.0037536593622135316, -0.003792373381166084, -0.0038313334072351945, -0.0038705394561532147, -0.003909991527832473, -0.003949689606298954, -0.003989633659627576, -0.004029823639879083, -0.00407025948303857, -0.004110941108955639, -0.004151868421286219, -0.004193041307436039, -0.004234459638505784, -0.004276123269237936, -0.004318032037965315, -0.004360185766561327, -0.00440258426039194, -0.0044452273082693766, -0.0044881146824075685, -0.004531246138379347, -0.0045746214150754, -0.004618240234664999, -0.004662102302558517, -0.004706207307371707, -0.00475055492089183, -0.004795144798045534, -0.0048399765768685835, -0.004885049878477405, -0.0049303643070424605, -0.004975919449763473, -0.005021714876846464, -0.005067750141482703, -0.0051140247798294475, -0.0051605383109926154, -0.005207290237011293, -0.005254280042844121, -0.005301507196357588, -0.005348971148316205, -0.005396671332374562, -0.00544460716507131, -0.00549277804582503, -0.005541183356932018, -0.005589822463565992, -0.005638694713779708, -0.005687799438508495, -0.005737135951575727, -0.0057867035497002235, -0.005836501512505557, -0.00588652910253133, -0.005936785565246373, -0.005987270129063853, -0.0060379820053583794, -0.006088920388485, -0.0061400844558001585, -0.0061914733676846035, -0.006243086267568234, -0.006294922281956868, -0.006346980520461005, -0.006399260075826485, -0.006451760023967106, -0.0065044794239992034, -0.006557417318278142, -0.006610572732436766, -0.006663944675425781, -0.006717532139556083, -0.006771334100542998, -0.00682534951755249, -0.0068795773332492646, -0.006934016473846815, -0.006988665849159394, -0.007043524352655897, -0.007098590861515666, -0.0071538642366862, -0.007209343322942787, -0.0072650269489500105, -0.007320913927325192, -0.007377003054703687, -0.007433293111806102, -0.0074897828635073615, -0.007546471058907683, -0.007603356431405379, -0.007660437698771569, -0.007717713563226723, -0.007775182711519029, -0.007832843815004653, -0.007890695529729801, -0.007948736496514593, -0.008006965341038794, -0.008065380673929328, -0.008123981090849577, -0.008182765172590515, -0.008241731485163587, -0.008300878579895367, -0.008360204993524007, -0.008419709248297382, -0.00847938985207303, -0.008539245298419809, -0.008599274066721264, -0.008659474622280703, -0.008719845416427998, -0.008780384886628037, -0.008841091456590873, -0.008901963536383548, -0.008962999522543535, -0.009024197798193844, -0.009085556733159746, -0.009147074684087117, -0.00920874999456236, -0.009270580995233956, -0.009332566003935531, -0.009394703325810539, -0.009456991253438442, -0.009519428066962456, -0.009582012034218795, -0.009644741410867413, -0.00970761444052425, -0.009770629354894924, -0.009833784373909905, -0.009897077705861112, -0.00996050754753993, -0.01002407208437665, -0.010087769490581298, -0.010151597929285817, -0.010215555552687643, -0.010279640502194601, -0.010343850908571107, -0.010408184892085736, -0.010472640562660004, -0.010537216020018489, -0.01060190935384016, -0.010666718643910979, -0.010731641960277663, -0.01079667736340274, -0.010861822904320681, -0.010927076624795258, -0.010992436557478051, -0.011057900726068031, -0.01112346714547229, -0.01118913382196784, -0.011254898753364483, -0.011320759929168712, -0.011386715330748674, -0.011452762931500101, -0.01151890069701324, -0.011585126585240768, -0.01165143854666662, -0.011717834524475763, -0.011784312454724877, -0.011850870266513915, -0.011917505882158487, -0.011984217217363174, -0.01205100218139557, -0.012117858677261173, -0.012184784601879032, -0.012251777846258183, -0.012318836295674759, -0.012385957829849869, -0.012453140323128158, -0.012520381644656974, -0.01258767965856629, -0.012655032224149135, -0.012722437196042718, -0.012789892424410065, -0.012857395755122273, -0.012924945029941213, -0.012992538086702858, -0.013060172759500997, -0.013127846878871457, -0.013195558271976791, -0.013263304762791342, -0.013331084172286721, -0.013398894318617672, -0.01346673301730828, -0.013534598081438481, -0.01360248732183093, -0.013670398547238097, -0.013738329564529646, -0.013806278178880058, -0.013874242193956443, -0.01394221941210655, -0.014010207634546943, -0.014078204661551325, -0.01414620829263894, -0.014214216326763153, -0.0142822265625, -0.014350236798236844, -0.014418244832361059, -0.01448624846344868, -0.014554245490453055, -0.01462223371289345, -0.014690210931043557, -0.01475817494611994, -0.014826123560470356, -0.014894054577761903, -0.01496196580316907, -0.015029855043561517, -0.01509772010769172, -0.015165558806382326, -0.015233368952713277, -0.01530114836220866, -0.015368894853023207, -0.015436606246128541, -0.015504280365499005, -0.01557191503829714, -0.015639508095058784, -0.01570705736987773, -0.01577456070058993, -0.01584201592895728, -0.015909420900850867, -0.01597677346643371, -0.016044071480343022, -0.016111312801871842, -0.016178495295150128, -0.01624561682932524, -0.01631267527874182, -0.016379668523120963, -0.016446594447738827, -0.01651345094360443, -0.016580235907636826, -0.01664694724284151, -0.01671358285848609, -0.016780140670275123, -0.01684661860052424, -0.016913014578333385, -0.016979326539759233, -0.01704555242798676, -0.017111690193499902, -0.017177737794251326, -0.01724369319583129, -0.01730955437163552, -0.017375319303032162, -0.01744098597952771, -0.01750655239893197, -0.017572016567521945, -0.017637376500204742, -0.017702630220679322, -0.01776777576159726, -0.017832811164722333, -0.017897734481089028, -0.017962543771159842, -0.018027237104981515, -0.01809181256234, -0.018156268232914264, -0.01822060221642889, -0.018284812622805402, -0.018348897572312357, -0.018412855195714183, -0.018476683634418702, -0.018540381040623347, -0.01860394557746007, -0.018667375419138887, -0.018730668751090092, -0.018793823770105075, -0.01885683868447575, -0.018919711714132585, -0.0189824410907812, -0.019045025058037544, -0.019107461871561558, -0.019169749799189457, -0.019231887121064464, -0.019293872129766042, -0.019355703130437638, -0.01941737844091288, -0.01947889639184025, -0.019540255326806154, -0.019601453602456465, -0.01966248958861645, -0.019723361668409125, -0.019784068238371966, -0.019844607708572003, -0.019904978502719294, -0.019965179058278736, -0.02002520782658019, -0.020085063272926966, -0.02014474387670262, -0.02020424813147599, -0.020263574545104628, -0.02032272163983641, -0.020381687952409484, -0.02044047203415042, -0.020499072451070674, -0.0205574877839612, -0.02061571662848541, -0.020673757595270202, -0.020731609309995343, -0.02078927041348097, -0.020846739561773277, -0.020904015426228426, -0.02096109669359462, -0.021017982066092317, -0.021074670261492637, -0.021131160013193893, -0.021187450070296307, -0.02124353919767481, -0.02129942617604999, -0.021355109802057216, -0.0214105888883138, -0.021465862263484334, -0.021520928772344104, -0.021575787275840603, -0.021630436651153183, -0.021684875791750734, -0.021739103607447508, -0.021793119024457002, -0.021846920985443916, -0.021900508449574217, -0.021953880392563234, -0.022007035806721857, -0.022059973701000796, -0.022112693101032893, -0.022165193049173512, -0.022217472604538994, -0.02226953084304313, -0.02232136685743177, -0.022372979757315396, -0.02242436866919984, -0.022475532736515, -0.02252647111964162, -0.022577182995936144, -0.022627667559753626, -0.022677924022468664, -0.02272795161249444, -0.022777749575299776, -0.02282731717342427, -0.022876653686491506, -0.02292575841122029, -0.022974630661434004, -0.02302326976806798, -0.02307167507917497, -0.02311984595992869, -0.023167781792625436, -0.023215481976683792, -0.02326294592864241, -0.02331017308215588, -0.023357162887988708, -0.02340391481400738, -0.023450428345170554, -0.0234967029835173, -0.023542738248153533, -0.023588533675236528, -0.023634088817957536, -0.023679403246522596, -0.02372447654813142, -0.02376930832695447, -0.02381389820410817, -0.02385824581762829, -0.023902350822441486, -0.023946212890334998, -0.023989831709924605, -0.024033206986620658, -0.024076338442592434, -0.02411922581673062, -0.02416186886460806, -0.02420426735843867, -0.024246421087034686, -0.024288329855762063, -0.024329993486494218, -0.02437141181756396, -0.02441258470371378, -0.02445351201604436, -0.02449419364196143, -0.024534629485120918, -0.024574819465372426, -0.024614763518701045, -0.02465446159716753, -0.024693913668846785, -0.024733119717764804, -0.024772079743833917, -0.02481079376278647, -0.024849261806106925, -0.02488748392096237, -0.024925460170131454, -0.024963190631931805, -0.025000675400145906, -0.025037914583945397, -0.02507490830781397, -0.02511165671146868, -0.025148159949779838, -0.02518441819268942, -0.025220431625128013, -0.025256200446930374, -0.02529172487274953, -0.025327005131969494, -0.025362041468616613, -0.025396834141269514, -0.02543138342296773, -0.025465689601118977, -0.025499752977405105, -0.025533573867686756, -0.02556715260190675, -0.025600489523992166, -0.025633584991755214, -0.02566643937679284, -0.025699053064385132, -0.025731426453392547, -0.025763559956151906, -0.025795453998371284, -0.025827109019023697, -0.025858525470239736, -0.02588970381719903, -0.025920644538020645, -0.025951348123652417, -0.02598181507775924, -0.02601204591661029, -0.02604204116896528, -0.026071801375959686, -0.026101327090989022, -0.026130618879592143, -0.026159677319333625, -0.026188502999685215, -0.026217096521906423, -0.026245458498924183, -0.026273589555211696, -0.026301490326666427, -0.026329161460487294, -0.026356603615051037, -0.026383817459787857, -0.026410803675056247, -0.02643756295201713, -0.026464095992507274, -0.02649040350891199, -0.026516486224037215, -0.026542344870980852, -0.026567980193003594, -0.026593392943399043, -0.026618583885363284, -0.026643553791863905, -0.026668303445508416, -0.026692833638412218, -0.026717145172066005, -0.026741238857202705, -0.02676511551366399, -0.026788775970266274, -0.02681222106466639, -0.02683545164322677, -0.026858468560880328, -0.026881272680994935, -0.026903864875237604, -0.026926246023438325, -0.026948417013453626, -0.026970378741029883, -0.026992132109666347, -0.027013678030477987, -0.027035017422058077, -0.02705615121034065, -0.027077080328462767, -0.027097805716626646, -0.027118328321961666, -0.027138649098386296, -0.027158769006469935, -0.02717868901329468, -0.027198410092317108, -0.027217933223229972, -0.027237259391823997, -0.02725638958984962, -0.027275324814878855, -0.027294066070167166, -0.02731261436451548, -0.027330970712132297, -0.027349136132495937, -0.027367111650216942, -0.02738489829490065, -0.02740249710100999, -0.02741990910772846, -0.027437135358823386, -0.027454176902509383, -0.027471034791312184, -0.02748771008193265, -0.02750420383511124, -0.02752051711549268, -0.027536650991491125, -0.027552606535155587, -0.027568384822035854, -0.02758398693104877, -0.027599413944345, -0.027614666947176198, -0.02762974702776273, -0.02764465527716182, -0.02765939278913627, -0.02767396066002369, -0.027688359988606286, -0.027702591875981245, -0.027716657425431664, -0.02773055774229816, -0.02774429393385103, -0.027757867109163167, -0.027771278378983515, -0.027784528855611317, -0.02779761965277101, -0.02781055188548787, -0.027823326669964343, -0.02783594512345721, -0.027848408364155485, -0.027860717511059077, -0.027872873683858306, -0.027884878002814223, -0.02789673158863976, -0.02790843556238176, -0.027919991045303894, -0.027931399158770395, -0.027942661024130774, -0.02795377776260545, -0.027964750495172244, -0.027975580342453944, -0.027986268424606733, -0.02799681586120965, -0.028007223771155033, -0.028017493272540002, -0.028027625482558924, -0.02803762151739694, -0.02804748249212458, -0.02805720952059339, -0.02806680371533267, -0.028076266187447307, -0.02808559804651673, -0.028094800400494967, -0.028103874355611812, -0.02811282101627524, -0.028121641484974837, -0.02813033686218654, -0.028138908246278446, -0.028147356733417932, -0.028155683417479854, -0.0281638893899561, -0.028171975739866226, -0.0281799435536695, -0.028187793915178037, -0.028195527905471293, -0.028203146602811813, -0.028210651082562228, -0.028218042417103604, -0.02822532167575499, -0.02823248992469444, -0.028239548226881146, -0.028246497641979063, -0.028253339226281825, -0.028260074032638968, -0.02826670311038352, -0.028273227505260994, -0.028279648259359687, -0.028285966411042394, -0.02829218299487951, -0.028298299041583454, -0.028304315577944574, -0.028310233626768412, -0.028316054206814354, -0.028321778332735734, -0.02832740701502134, -0.028332941259938363, -0.028338382069476673, -0.028343730441294724, -0.02834898736866668, -0.028354153840431138, -0.02835923084094124, -0.02836421935001622, -0.028369120342894415, -0.028373934790187766, -0.028378663657837713, -0.028383307907072622, -0.02838786849436661, -0.028392346371399903, -0.028396742485020575, -0.028401057777207868, -0.02840529318503687, -0.028409449640644742, -0.028413528071198402, -0.028417529398863647, -0.028421454540775794, -0.028425304409011764, -0.028429079910563655, -0.028432781947313794, -0.028436411416011238, -0.028439969208249753, -0.028443456210447294, -0.0284468733038269, -0.0284502213643991, -0.02845350126294576, -0.02845671386500543, -0.028459860030860068, -0.028462940615523312, -0.02846595646873018, -0.028468908434928154, -0.02847179735326983, -0.02847462405760692, -0.028477389376485706, -0.028480094133143962, -0.0284827391455093, -0.028485325226198906, -0.028487853182520742, -0.028490323816476128, -0.028492737924763763, -0.028495096298785112, -0.028497399724651255, -0.028499648983191024, -0.028501844849960677, -0.028503988095254777, -0.028506079484118565, -0.028508119776361668, -0.028510109726573144, -0.02851205008413789, -0.028513941593254374, -0.028515784992953742, -0.028517581017120208, -0.02851933039451276, -0.028521033848788204, -0.0285226920985255, -0.02852430585725134, -0.028525875833467072, -0.028527402730676846, -0.028528887247417048, -0.028530330077286954, -0.02853173190898065, -0.028533093426320155, -0.028534415308289807, -0.02853569822907179, -0.02853694285808291, -0.028538149860012515, -0.028539319894861626, -0.0285404536179832, -0.028541551680123543, -0.028542614727464877, -0.028543643401669018, -0.028544638339922126, -0.028545600174980666, -0.0285465295352183, -0.028547427044673997, -0.02854829332310107, -0.028549128986017365, -0.02854993464475643, -0.028550710906519693, -0.02855145837442965, -0.02855217764758412, -0.028552869321111278, -0.028553533986225874, -0.028554172230286255, -0.02855478463685237, -0.028555371785744653, -0.028555934253103845, -0.028556472611451687, -0.02855698742975246, -0.028557479273475392, -0.02855794870465793, -0.02855839628196979, -0.028558822560777825, -0.028559228093211684, -0.02855961342823024, -0.028559979111688807, -0.028560325686407012, -0.028560653692237467, -0.028560963666135163, -0.028561256142227417, -0.028561531651884662, -0.02856179072379177, -0.028562033884020063, -0.02856226165609992, -0.02856247456109401, -0.028562673117671092, -0.028562857842180347, -0.028563029248726342, -0.028563187849244432, -0.02856333415357673, -0.028563468669548574, -0.028563591903045398, -0.028563704358090154, -0.028563806536921112, -0.028563898940070095, -0.028563982066441118, -0.028564056413389403, -0.028564122476800763, -0.028564180751171325, -0.02856423172968758, -0.02856427590430678, -0.028564313765837512, -0.02856434580402069, -0.028564372507610677, -0.028564394364456697, -0.02856441186158444, -0.028564425485277874, -0.028564435721161217, -0.028564443054281068, -0.028564447969188677, -0.028564450950022295, -0.02856445248058972, -0.028564453044450787],
            "is_overridable": False,
            "sampling_rate": 1000000000.0,
        },
        "zero_wf": {
            "type": "constant",
            "sample": 0.0,
        },
    },
    "digital_waveforms": {
        "ON": {
            "samples": [(1, 0)],
        },
    },
    "integration_weights": {
        "constant_weights": {
            "cosine": [(1.0, 1004000)],
            "sine": [(0.0, 1004000)],
        },
    },
    "mixers": {},
}


