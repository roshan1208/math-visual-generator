// Register every 3D shot here: the key is the composition id used in script.json "shots3d"[].comp.
// Name shots <video>_<what> (e.g. antipodes_globe) so videos never share or overwrite each other's shots.
import {DemoGlobe} from './demo_globe';
import {AntipodesGlobe} from './antipodes_globe';
import {AntipodesTurn} from './antipodes_turn';
import {AntipodesCircles} from './antipodes_circles';
import {AntipodesSeam} from './antipodes_seam';
import {AntipodesFinale} from './antipodes_finale';
import {LagrangePointsLandscape} from './lagrange_points_landscape';
import {LagrangePointsHilltop} from './lagrange_points_hilltop';
import {LagrangePointsTrojans} from './lagrange_points_trojans';
import {GravityTunnelChords} from './gravity_tunnel_chords';
import {GravityTunnelDrop} from './gravity_tunnel_drop';
import {GravityTunnelFinale} from './gravity_tunnel_finale';
import {SquareDrillFinale} from './square_drill_finale';
import {SquareDrillFloat} from './square_drill_float';
import {SquareDrillHook} from './square_drill_hook';
import {ThumbSquareDrill} from './thumb_square_drill';
import {ThumbWagonWheel} from './thumb_wagon_wheel';
import {ThumbChaosPendulum} from './thumb_chaos_pendulum';
import {ThumbSunflower} from './thumb_sunflower';
import {ThumbSunlightAge} from './thumb_sunlight_age';
import {ThumbMovingSofa} from './thumb_moving_sofa';
import {ThumbFourierDraw} from './thumb_fourier_draw';
import {ThumbFoucault} from './thumb_foucault';
import {ThumbFourthDimension} from './thumb_fourth_dimension';
import {ThumbCoinRotation} from './thumb_coin_rotation';
import {ThumbWhyThree} from './thumb_why_three';
import {ThumbBirthday} from './thumb_birthday';
import {ThumbCardShuffle} from './thumb_card_shuffle';
import {ThumbGravityTunnel} from './thumb_gravity_tunnel';
import {ThumbPointNine} from './thumb_point_nine';
import {ThumbMinusTwelfth} from './thumb_minus_twelfth';
import {ThumbInfiniteJar} from './thumb_infinite_jar';
import {ThumbAntipodes} from './thumb_antipodes';
import {ThumbBenford} from './thumb_benford';
import {ThumbCicadaPrimes} from './thumb_cicada_primes';
import {ThumbLagrangePoints} from './thumb_lagrange_points';
import {ThumbLineUniverse} from './thumb_line_universe';
import {ThumbSolar} from './thumb_solar';
import {ThumbLive1} from './thumb_live1';
import {ThumbLive2} from './thumb_live2';
import {ThumbMagenta} from './thumb_magenta';
import {ThumbScreenYellow} from './thumb_screen_yellow';
import {ScreenYellowSlab} from './screen_yellow_slab';
import {ScreenYellowDive} from './screen_yellow_dive';
import {ScreenYellowFinale} from './screen_yellow_finale';
import {SliceEinsteinReel} from './slice_einstein_reel';
import {PaperFoldReel} from './paper_fold_reel';
import {GravityTunnelReel} from './gravity_tunnel_reel';
import {InfiniteHotelReel} from './infinite_hotel_reel';
import {SquareDrillReel} from './square_drill_reel';
import {EinsteinTileReel} from './einstein_tile_reel';
import {CardShuffleReel} from './card_shuffle_reel';
import {WhyThreeClap} from './why_three_clap';
import {WhyThreeDial} from './why_three_dial';
import {WhyThreeKnot} from './why_three_knot';
import {WhyThreeOrbits} from './why_three_orbits';
import {WhyThreeSpread} from './why_three_spread';
import {EinsteinTileHook} from './einstein_tile_hook';
import {EinsteinTileFlip} from './einstein_tile_flip';
import {EinsteinTileSpectre} from './einstein_tile_spectre';
import {EinsteinTileFinale} from './einstein_tile_finale';

import {BlackHoleProof} from './black_hole_proof';
import {BlackHoleReel} from './black_hole_reel';
import {MagentaRoom} from './magenta_room';
import {MagentaRing} from './magenta_ring';
import {MagentaPhone} from './magenta_phone';
import {MagentaCd} from './magenta_cd';
import {MagentaBrown} from './magenta_brown';
import {MagentaFinale} from './magenta_finale';
import {SunlightAgeHook} from './sunlight_age_hook';
import {Tv4kRoom} from './tv4k_room';
import {ThumbTv4k} from './thumb_tv4k';
import {ThumbPizzaSize} from './thumb_pizza_size';
import {SunlightAgeCut} from './sunlight_age_cut';
import {SunlightAgeTank} from './sunlight_age_tank';
import {FoucaultGlobe} from './foucault_globe';
import {FoucaultReal} from './foucault_real';
import {MovingSofaHall} from './moving_sofa_hall';
import {PizzaTable} from './pizza_table';
import {MinusTwelfthRoad} from './minus_twelfth_road';
import {MinusTwelfthLamp} from './minus_twelfth_lamp';
import {MinusTwelfthPlates} from './minus_twelfth_plates';
// spec-driven shots (core/SPEC.md): one component renders any shots.json
import {SpecShot} from '../kit/SpecShot';
import {SignatureFrameComp} from '../kit/frame';

export const SHOTS = {
  spec_shot: SpecShot,
  signature_frame: SignatureFrameComp,
  black_hole_proof: BlackHoleProof,
  black_hole_reel: BlackHoleReel,
  magenta_room: MagentaRoom,
  magenta_ring: MagentaRing,
  magenta_phone: MagentaPhone,
  magenta_cd: MagentaCd,
  magenta_brown: MagentaBrown,
  magenta_finale: MagentaFinale,
  sunlight_age_hook: SunlightAgeHook,
  tv4k_room: Tv4kRoom,
  thumb_tv4k: ThumbTv4k,
  thumb_pizza_size: ThumbPizzaSize,
  sunlight_age_cut: SunlightAgeCut,
  sunlight_age_tank: SunlightAgeTank,
  foucault_globe: FoucaultGlobe,
  foucault_real: FoucaultReal,
  moving_sofa_hall: MovingSofaHall,
  pizza_table: PizzaTable,
  minus_twelfth_road: MinusTwelfthRoad,
  minus_twelfth_lamp: MinusTwelfthLamp,
  minus_twelfth_plates: MinusTwelfthPlates,
  einstein_tile_hook: EinsteinTileHook,
  einstein_tile_flip: EinsteinTileFlip,
  einstein_tile_spectre: EinsteinTileSpectre,
  einstein_tile_finale: EinsteinTileFinale,
  demo_globe: DemoGlobe,
  antipodes_globe: AntipodesGlobe,
  antipodes_turn: AntipodesTurn,
  antipodes_circles: AntipodesCircles,
  antipodes_seam: AntipodesSeam,
  antipodes_finale: AntipodesFinale,
  lagrange_points_landscape: LagrangePointsLandscape,
  lagrange_points_hilltop: LagrangePointsHilltop,
  lagrange_points_trojans: LagrangePointsTrojans,
  gravity_tunnel_drop: GravityTunnelDrop,
  gravity_tunnel_chords: GravityTunnelChords,
  gravity_tunnel_finale: GravityTunnelFinale,
  why_three_dial: WhyThreeDial,
  square_drill_hook: SquareDrillHook,
  square_drill_float: SquareDrillFloat,
  square_drill_finale: SquareDrillFinale,
  thumb_square_drill: ThumbSquareDrill,
  thumb_wagon_wheel: ThumbWagonWheel,
  thumb_chaos_pendulum: ThumbChaosPendulum,
  thumb_sunflower: ThumbSunflower,
  thumb_sunlight_age: ThumbSunlightAge,
  thumb_moving_sofa: ThumbMovingSofa,
  thumb_fourier_draw: ThumbFourierDraw,
  thumb_foucault: ThumbFoucault,
  thumb_fourth_dimension: ThumbFourthDimension,
  thumb_coin_rotation: ThumbCoinRotation,
  thumb_why_three: ThumbWhyThree,
  thumb_birthday: ThumbBirthday,
  thumb_card_shuffle: ThumbCardShuffle,
  thumb_gravity_tunnel: ThumbGravityTunnel,
  thumb_point_nine: ThumbPointNine,
  thumb_minus_twelfth: ThumbMinusTwelfth,
  thumb_infinite_jar: ThumbInfiniteJar,
  thumb_antipodes: ThumbAntipodes,
  thumb_benford: ThumbBenford,
  thumb_cicada_primes: ThumbCicadaPrimes,
  thumb_lagrange_points: ThumbLagrangePoints,
  thumb_line_universe: ThumbLineUniverse,
  thumb_solar: ThumbSolar,
  thumb_live1: ThumbLive1,
  thumb_live2: ThumbLive2,
  thumb_magenta: ThumbMagenta,
  thumb_screen_yellow: ThumbScreenYellow,
  why_three_orbits: WhyThreeOrbits,
  why_three_clap: WhyThreeClap,
  why_three_knot: WhyThreeKnot,
  why_three_spread: WhyThreeSpread,
  screen_yellow_slab: ScreenYellowSlab,
  screen_yellow_dive: ScreenYellowDive,
  screen_yellow_finale: ScreenYellowFinale,
  slice_einstein_reel: SliceEinsteinReel,
  paper_fold_reel: PaperFoldReel,
  gravity_tunnel_reel: GravityTunnelReel,
  infinite_hotel_reel: InfiniteHotelReel,
  square_drill_reel: SquareDrillReel,
  einstein_tile_reel: EinsteinTileReel,
  card_shuffle_reel: CardShuffleReel,
};
