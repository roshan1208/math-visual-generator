// Register every 3D shot here: the key is the composition id used in script.json "shots3d"[].comp.
// Name shots <video>_<what> (e.g. antipodes_globe) so videos never share or overwrite each other's shots.
import {DemoGlobe} from './demo_globe';
import {GravityTunnelChords} from './gravity_tunnel_chords';
import {GravityTunnelDrop} from './gravity_tunnel_drop';
import {GravityTunnelFinale} from './gravity_tunnel_finale';
import {WhyThreeClap} from './why_three_clap';
import {WhyThreeDial} from './why_three_dial';
import {WhyThreeKnot} from './why_three_knot';
import {WhyThreeOrbits} from './why_three_orbits';

export const SHOTS = {
  demo_globe: DemoGlobe,
  gravity_tunnel_drop: GravityTunnelDrop,
  gravity_tunnel_chords: GravityTunnelChords,
  gravity_tunnel_finale: GravityTunnelFinale,
  why_three_dial: WhyThreeDial,
  why_three_orbits: WhyThreeOrbits,
  why_three_clap: WhyThreeClap,
  why_three_knot: WhyThreeKnot,
};
