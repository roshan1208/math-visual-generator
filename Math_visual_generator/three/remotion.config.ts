import path from 'path';
import {Config} from '@remotion/cli/config';

Config.setVideoImageFormat('jpeg');
Config.setJpegQuality(95);
Config.setOverwriteOutput(true);
// node_modules is a junction to Longform's: keep this project's webpack cache out of it.
Config.overrideWebpackConfig((c) => ({
  ...c,
  cache: c.cache && typeof c.cache === 'object' && c.cache.type === 'filesystem'
    ? {...c.cache, cacheDirectory: path.join(process.cwd(), '.webpack-cache')} : c.cache,
}));
