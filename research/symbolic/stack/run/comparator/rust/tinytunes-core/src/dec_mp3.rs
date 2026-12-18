//! Step 5 piece: native MP3 (MPEG Layer III) DECODE.
//! Std-only Rust port of ministries/mp3.py + mp3_tables.py,
//! with the discards/report contract of ministries/decoder.py
//! (mp3_discards / mp3_probe_report / Mp3Stats.report).
//! Python remains the reference oracle.
//!
//! Algorithm and normative tables ported (via the Python
//! port) from minimp3 (CC0-1.0 public domain,
//! https://github.com/lieff/minimp3), scalar paths, float
//! output. What is TinyTunes' own: header scan/probe,
//! Xing/LAME delay trim, discards REPORT (bitrate,
//! bandwidth, joint/MS shares, reservoir, block types),
//! and the honesty bounds.
//!
//! Bounds (owner-ruled, never guessed): intensity-stereo
//! frames, free format, Layer I/II, and mid-file
//! rate/channel changes are detected by header scan and
//! returned as Err("FALLBACK: <reason>") for the caller's
//! honest FFmpeg fallback. CRC is counted, not verified.
//! MP3 is lossy: samples are reconstructed, exactness is
//! labelled as such in report_json.
//!
//! Deviations from Python, corrupt-input only (valid
//! streams decode identically): out-of-range table/buffer
//! reads that raise IndexError in Python yield 0 / are
//! skipped here instead of panicking.

use std::collections::BTreeMap;
use std::sync::OnceLock;

// ---------------------------------------------------------------- public API

pub struct Mp3Decoded {
    /// Deinterleaved native-rate channels, delay/padding trimmed.
    pub channels: Vec<Vec<f64>>,
    pub sample_rate: u32,
    /// JSON array: decoder.py mp3_discards(info, stats).
    pub discards_json: String,
    /// JSON object: decoder.py mp3_probe_report(path, info, stats).
    pub report_json: String,
}

/// True when step 3/5 owns this stream (scan succeeds and no
/// fallback bound is hit). Mirrors Python is_owned_mp3.
pub fn is_owned_mp3(bytes: &[u8]) -> bool {
    match scan_mp3_bytes(bytes) {
        Some(info) => info.fallback_reason.is_none(),
        None => false,
    }
}

/// Decode at native rate/channels. Err starts with
/// "FALLBACK:" for honest-fallback bounds (intensity
/// stereo, free format, Layer I/II, mid-file rate/channel
/// change); other errors are plain.
pub fn decode_mp3(bytes: &[u8]) -> Result<Mp3Decoded, String> {
    let info = match scan_mp3_bytes(bytes) {
        Some(info) => info,
        None => return Err("not an MP3 stream".to_string()),
    };
    if let Some(reason) = &info.fallback_reason {
        return Err(format!("FALLBACK: {reason}"));
    }
    let (interleaved, stats) = decode_native(bytes, &info)?;
    let nch = info.channels;
    let frames = interleaved.len() / nch;
    let mut channels: Vec<Vec<f64>> = vec![Vec::with_capacity(frames); nch];
    for (i, s) in interleaved.iter().enumerate() {
        channels[i % nch].push(*s);
    }
    Ok(Mp3Decoded {
        channels,
        sample_rate: info.sample_rate as u32,
        discards_json: discards_json(&info, &stats),
        report_json: report_json(&info, &stats),
    })
}

// ---------------------------------------------------------------- tables
// Transcribed from ministries/mp3_tables.py (minimp3 CC0).

static SCF_LONG: &[&[i32]] = &[&[6,6,6,6,6,6,8,10,12,14,16,20,24,28,32,38,46,52,60,68,58,54,0],&[12,12,12,12,12,12,16,20,24,28,32,40,48,56,64,76,90,2,2,2,2,2,0],&[6,6,6,6,6,6,8,10,12,14,16,20,24,28,32,38,46,52,60,68,58,54,0],&[6,6,6,6,6,6,8,10,12,14,16,18,22,26,32,38,46,54,62,70,76,36,0],&[6,6,6,6,6,6,8,10,12,14,16,20,24,28,32,38,46,52,60,68,58,54,0],&[4,4,4,4,4,4,6,6,8,8,10,12,16,20,24,28,34,42,50,54,76,158,0],&[4,4,4,4,4,4,6,6,6,8,10,12,16,18,22,28,34,40,46,54,54,192,0],&[4,4,4,4,4,4,6,6,8,10,12,16,20,24,30,38,46,56,68,84,102,26,0]];
static SCF_SHORT: &[&[i32]] = &[&[4,4,4,4,4,4,4,4,4,6,6,6,8,8,8,10,10,10,12,12,12,14,14,14,18,18,18,24,24,24,30,30,30,40,40,40,18,18,18,0],&[8,8,8,8,8,8,8,8,8,12,12,12,16,16,16,20,20,20,24,24,24,28,28,28,36,36,36,2,2,2,2,2,2,2,2,2,26,26,26,0],&[4,4,4,4,4,4,4,4,4,6,6,6,6,6,6,8,8,8,10,10,10,14,14,14,18,18,18,26,26,26,32,32,32,42,42,42,18,18,18,0],&[4,4,4,4,4,4,4,4,4,6,6,6,8,8,8,10,10,10,12,12,12,14,14,14,18,18,18,24,24,24,32,32,32,44,44,44,12,12,12,0],&[4,4,4,4,4,4,4,4,4,6,6,6,8,8,8,10,10,10,12,12,12,14,14,14,18,18,18,24,24,24,30,30,30,40,40,40,18,18,18,0],&[4,4,4,4,4,4,4,4,4,4,4,4,6,6,6,8,8,8,10,10,10,12,12,12,14,14,14,18,18,18,22,22,22,30,30,30,56,56,56,0],&[4,4,4,4,4,4,4,4,4,4,4,4,6,6,6,6,6,6,10,10,10,12,12,12,14,14,14,16,16,16,20,20,20,26,26,26,66,66,66,0],&[4,4,4,4,4,4,4,4,4,4,4,4,6,6,6,8,8,8,12,12,12,16,16,16,20,20,20,26,26,26,34,34,34,42,42,42,12,12,12,0]];
static SCF_MIXED: &[&[i32]] = &[&[6,6,6,6,6,6,6,6,6,8,8,8,10,10,10,12,12,12,14,14,14,18,18,18,24,24,24,30,30,30,40,40,40,18,18,18,0],&[12,12,12,4,4,4,8,8,8,12,12,12,16,16,16,20,20,20,24,24,24,28,28,28,36,36,36,2,2,2,2,2,2,2,2,2,26,26,26,0],&[6,6,6,6,6,6,6,6,6,6,6,6,8,8,8,10,10,10,14,14,14,18,18,18,26,26,26,32,32,32,42,42,42,18,18,18,0],&[6,6,6,6,6,6,6,6,6,8,8,8,10,10,10,12,12,12,14,14,14,18,18,18,24,24,24,32,32,32,44,44,44,12,12,12,0],&[6,6,6,6,6,6,6,6,6,8,8,8,10,10,10,12,12,12,14,14,14,18,18,18,24,24,24,30,30,30,40,40,40,18,18,18,0],&[4,4,4,4,4,4,6,6,4,4,4,6,6,6,8,8,8,10,10,10,12,12,12,14,14,14,18,18,18,22,22,22,30,30,30,56,56,56,0],&[4,4,4,4,4,4,6,6,4,4,4,6,6,6,6,6,6,10,10,10,12,12,12,14,14,14,16,16,16,20,20,20,26,26,26,66,66,66,0],&[4,4,4,4,4,4,6,6,4,4,4,6,6,6,8,8,8,12,12,12,16,16,16,20,20,20,26,26,26,34,34,34,42,42,42,12,12,12,0]];
static TAB32: &[i32] = &[130,162,193,209,44,28,76,140,9,9,9,9,9,9,9,9,190,254,222,238,126,94,157,157,109,61,173,205];
static TAB33: &[i32] = &[252,236,220,204,188,172,156,140,124,108,92,76,60,44,28,12];
static TABINDEX: &[i32] = &[0,32,64,98,0,132,180,218,292,364,426,538,648,746,0,1126,1460,1460,1460,1460,1460,1460,1460,1460,1842,1842,1842,1842,1842,1842,1842,1842];
static LINBITS: &[i32] = &[0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,2,3,4,6,8,10,13,4,5,6,7,8,9,11,13];
static SYNTH_WIN: &[f64] = &[-1.0,26.0,-31.0,208.0,218.0,401.0,-519.0,2063.0,2000.0,4788.0,-5517.0,7134.0,5959.0,35640.0,-39336.0,74992.0,-1.0,24.0,-35.0,202.0,222.0,347.0,-581.0,2080.0,1952.0,4425.0,-5879.0,7640.0,5288.0,33791.0,-41176.0,74856.0,-1.0,21.0,-38.0,196.0,225.0,294.0,-645.0,2087.0,1893.0,4063.0,-6237.0,8092.0,4561.0,31947.0,-43006.0,74630.0,-1.0,19.0,-41.0,190.0,227.0,244.0,-711.0,2085.0,1822.0,3705.0,-6589.0,8492.0,3776.0,30112.0,-44821.0,74313.0,-1.0,17.0,-45.0,183.0,228.0,197.0,-779.0,2075.0,1739.0,3351.0,-6935.0,8840.0,2935.0,28289.0,-46617.0,73908.0,-1.0,16.0,-49.0,176.0,228.0,153.0,-848.0,2057.0,1644.0,3004.0,-7271.0,9139.0,2037.0,26482.0,-48390.0,73415.0,-2.0,14.0,-53.0,169.0,227.0,111.0,-919.0,2032.0,1535.0,2663.0,-7597.0,9389.0,1082.0,24694.0,-50137.0,72835.0,-2.0,13.0,-58.0,161.0,224.0,72.0,-991.0,2001.0,1414.0,2330.0,-7910.0,9592.0,70.0,22929.0,-51853.0,72169.0,-2.0,11.0,-63.0,154.0,221.0,36.0,-1064.0,1962.0,1280.0,2006.0,-8209.0,9750.0,-998.0,21189.0,-53534.0,71420.0,-2.0,10.0,-68.0,147.0,215.0,2.0,-1137.0,1919.0,1131.0,1692.0,-8491.0,9863.0,-2122.0,19478.0,-55178.0,70590.0,-3.0,9.0,-73.0,139.0,208.0,-29.0,-1210.0,1870.0,970.0,1388.0,-8755.0,9935.0,-3300.0,17799.0,-56778.0,69679.0,-3.0,8.0,-79.0,132.0,200.0,-57.0,-1283.0,1817.0,794.0,1095.0,-8998.0,9966.0,-4533.0,16155.0,-58333.0,68692.0,-4.0,7.0,-85.0,125.0,189.0,-83.0,-1356.0,1759.0,605.0,814.0,-9219.0,9959.0,-5818.0,14548.0,-59838.0,67629.0,-4.0,7.0,-91.0,117.0,177.0,-106.0,-1428.0,1698.0,402.0,545.0,-9416.0,9916.0,-7154.0,12980.0,-61289.0,66494.0,-5.0,6.0,-97.0,111.0,163.0,-127.0,-1498.0,1634.0,185.0,288.0,-9585.0,9838.0,-8540.0,11455.0,-62684.0,65290.0];
static TABS: &[i32] = &[0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,785,785,785,785,784,784,784,784,513,513,513,513,513,513,513,513,256,256,256,256,256,256,256,256,256,256,256,256,256,256,256,256,-255,1313,1298,1282,785,785,785,785,784,784,784,784,769,769,769,769,256,256,256,256,256,256,256,256,256,256,256,256,256,256,256,256,290,288,-255,1313,1298,1282,769,769,769,769,529,529,529,529,529,529,529,529,528,528,528,528,528,528,528,528,512,512,512,512,512,512,512,512,290,288,-253,-318,-351,-367,785,785,785,785,784,784,784,784,769,769,769,769,256,256,256,256,256,256,256,256,256,256,256,256,256,256,256,256,819,818,547,547,275,275,275,275,561,560,515,546,289,274,288,258,-254,-287,1329,1299,1314,1312,1057,1057,1042,1042,1026,1026,784,784,784,784,529,529,529,529,529,529,529,529,769,769,769,769,768,768,768,768,563,560,306,306,291,259,-252,-413,-477,-542,1298,-575,1041,1041,784,784,784,784,769,769,769,769,256,256,256,256,256,256,256,256,256,256,256,256,256,256,256,256,-383,-399,1107,1092,1106,1061,849,849,789,789,1104,1091,773,773,1076,1075,341,340,325,309,834,804,577,577,532,532,516,516,832,818,803,816,561,561,531,531,515,546,289,289,288,258,-252,-429,-493,-559,1057,1057,1042,1042,529,529,529,529,529,529,529,529,784,784,784,784,769,769,769,769,512,512,512,512,512,512,512,512,-382,1077,-415,1106,1061,1104,849,849,789,789,1091,1076,1029,1075,834,834,597,581,340,340,339,324,804,833,532,532,832,772,818,803,817,787,816,771,290,290,290,290,288,258,-253,-349,-414,-447,-463,1329,1299,-479,1314,1312,1057,1057,1042,1042,1026,1026,785,785,785,785,784,784,784,784,769,769,769,769,768,768,768,768,-319,851,821,-335,836,850,805,849,341,340,325,336,533,533,579,579,564,564,773,832,578,548,563,516,321,276,306,291,304,259,-251,-572,-733,-830,-863,-879,1041,1041,784,784,784,784,769,769,769,769,256,256,256,256,256,256,256,256,256,256,256,256,256,256,256,256,-511,-527,-543,1396,1351,1381,1366,1395,1335,1380,-559,1334,1138,1138,1063,1063,1350,1392,1031,1031,1062,1062,1364,1363,1120,1120,1333,1348,881,881,881,881,375,374,359,373,343,358,341,325,791,791,1123,1122,-703,1105,1045,-719,865,865,790,790,774,774,1104,1029,338,293,323,308,-799,-815,833,788,772,818,803,816,322,292,307,320,561,531,515,546,289,274,288,258,-251,-525,-605,-685,-765,-831,-846,1298,1057,1057,1312,1282,785,785,785,785,784,784,784,784,769,769,769,769,512,512,512,512,512,512,512,512,1399,1398,1383,1367,1382,1396,1351,-511,1381,1366,1139,1139,1079,1079,1124,1124,1364,1349,1363,1333,882,882,882,882,807,807,807,807,1094,1094,1136,1136,373,341,535,535,881,775,867,822,774,-591,324,338,-671,849,550,550,866,864,609,609,293,336,534,534,789,835,773,-751,834,804,308,307,833,788,832,772,562,562,547,547,305,275,560,515,290,290,-252,-397,-477,-557,-622,-653,-719,-735,-750,1329,1299,1314,1057,1057,1042,1042,1312,1282,1024,1024,785,785,785,785,784,784,784,784,769,769,769,769,-383,1127,1141,1111,1126,1140,1095,1110,869,869,883,883,1079,1109,882,882,375,374,807,868,838,881,791,-463,867,822,368,263,852,837,836,-543,610,610,550,550,352,336,534,534,865,774,851,821,850,805,593,533,579,564,773,832,578,578,548,548,577,577,307,276,306,291,516,560,259,259,-250,-2107,-2507,-2764,-2909,-2974,-3007,-3023,1041,1041,1040,1040,769,769,769,769,256,256,256,256,256,256,256,256,256,256,256,256,256,256,256,256,-767,-1052,-1213,-1277,-1358,-1405,-1469,-1535,-1550,-1582,-1614,-1647,-1662,-1694,-1726,-1759,-1774,-1807,-1822,-1854,-1886,1565,-1919,-1935,-1951,-1967,1731,1730,1580,1717,-1983,1729,1564,-1999,1548,-2015,-2031,1715,1595,-2047,1714,-2063,1610,-2079,1609,-2095,1323,1323,1457,1457,1307,1307,1712,1547,1641,1700,1699,1594,1685,1625,1442,1442,1322,1322,-780,-973,-910,1279,1278,1277,1262,1276,1261,1275,1215,1260,1229,-959,974,974,989,989,-943,735,478,478,495,463,506,414,-1039,1003,958,1017,927,942,987,957,431,476,1272,1167,1228,-1183,1256,-1199,895,895,941,941,1242,1227,1212,1135,1014,1014,490,489,503,487,910,1013,985,925,863,894,970,955,1012,847,-1343,831,755,755,984,909,428,366,754,559,-1391,752,486,457,924,997,698,698,983,893,740,740,908,877,739,739,667,667,953,938,497,287,271,271,683,606,590,712,726,574,302,302,738,736,481,286,526,725,605,711,636,724,696,651,589,681,666,710,364,467,573,695,466,466,301,465,379,379,709,604,665,679,316,316,634,633,436,436,464,269,424,394,452,332,438,363,347,408,393,448,331,422,362,407,392,421,346,406,391,376,375,359,1441,1306,-2367,1290,-2383,1337,-2399,-2415,1426,1321,-2431,1411,1336,-2447,-2463,-2479,1169,1169,1049,1049,1424,1289,1412,1352,1319,-2495,1154,1154,1064,1064,1153,1153,416,390,360,404,403,389,344,374,373,343,358,372,327,357,342,311,356,326,1395,1394,1137,1137,1047,1047,1365,1392,1287,1379,1334,1364,1349,1378,1318,1363,792,792,792,792,1152,1152,1032,1032,1121,1121,1046,1046,1120,1120,1030,1030,-2895,1106,1061,1104,849,849,789,789,1091,1076,1029,1090,1060,1075,833,833,309,324,532,532,832,772,818,803,561,561,531,560,515,546,289,274,288,258,-250,-1179,-1579,-1836,-1996,-2124,-2253,-2333,-2413,-2477,-2542,-2574,-2607,-2622,-2655,1314,1313,1298,1312,1282,785,785,785,785,1040,1040,1025,1025,768,768,768,768,-766,-798,-830,-862,-895,-911,-927,-943,-959,-975,-991,-1007,-1023,-1039,-1055,-1070,1724,1647,-1103,-1119,1631,1767,1662,1738,1708,1723,-1135,1780,1615,1779,1599,1677,1646,1778,1583,-1151,1777,1567,1737,1692,1765,1722,1707,1630,1751,1661,1764,1614,1736,1676,1763,1750,1645,1598,1721,1691,1762,1706,1582,1761,1566,-1167,1749,1629,767,766,751,765,494,494,735,764,719,749,734,763,447,447,748,718,477,506,431,491,446,476,461,505,415,430,475,445,504,399,460,489,414,503,383,474,429,459,502,502,746,752,488,398,501,473,413,472,486,271,480,270,-1439,-1455,1357,-1471,-1487,-1503,1341,1325,-1519,1489,1463,1403,1309,-1535,1372,1448,1418,1476,1356,1462,1387,-1551,1475,1340,1447,1402,1386,-1567,1068,1068,1474,1461,455,380,468,440,395,425,410,454,364,467,466,464,453,269,409,448,268,432,1371,1473,1432,1417,1308,1460,1355,1446,1459,1431,1083,1083,1401,1416,1458,1445,1067,1067,1370,1457,1051,1051,1291,1430,1385,1444,1354,1415,1400,1443,1082,1082,1173,1113,1186,1066,1185,1050,-1967,1158,1128,1172,1097,1171,1081,-1983,1157,1112,416,266,375,400,1170,1142,1127,1065,793,793,1169,1033,1156,1096,1141,1111,1155,1080,1126,1140,898,898,808,808,897,897,792,792,1095,1152,1032,1125,1110,1139,1079,1124,882,807,838,881,853,791,-2319,867,368,263,822,852,837,866,806,865,-2399,851,352,262,534,534,821,836,594,594,549,549,593,593,533,533,848,773,579,579,564,578,548,563,276,276,577,576,306,291,516,560,305,305,275,259,-251,-892,-2058,-2620,-2828,-2957,-3023,-3039,1041,1041,1040,1040,769,769,769,769,256,256,256,256,256,256,256,256,256,256,256,256,256,256,256,256,-511,-527,-543,-559,1530,-575,-591,1528,1527,1407,1526,1391,1023,1023,1023,1023,1525,1375,1268,1268,1103,1103,1087,1087,1039,1039,1523,-604,815,815,815,815,510,495,509,479,508,463,507,447,431,505,415,399,-734,-782,1262,-815,1259,1244,-831,1258,1228,-847,-863,1196,-879,1253,987,987,748,-767,493,493,462,477,414,414,686,669,478,446,461,445,474,429,487,458,412,471,1266,1264,1009,1009,799,799,-1019,-1276,-1452,-1581,-1677,-1757,-1821,-1886,-1933,-1997,1257,1257,1483,1468,1512,1422,1497,1406,1467,1496,1421,1510,1134,1134,1225,1225,1466,1451,1374,1405,1252,1252,1358,1480,1164,1164,1251,1251,1238,1238,1389,1465,-1407,1054,1101,-1423,1207,-1439,830,830,1248,1038,1237,1117,1223,1148,1236,1208,411,426,395,410,379,269,1193,1222,1132,1235,1221,1116,976,976,1192,1162,1177,1220,1131,1191,963,963,-1647,961,780,-1663,558,558,994,993,437,408,393,407,829,978,813,797,947,-1743,721,721,377,392,844,950,828,890,706,706,812,859,796,960,948,843,934,874,571,571,-1919,690,555,689,421,346,539,539,944,779,918,873,932,842,903,888,570,570,931,917,674,674,-2575,1562,-2591,1609,-2607,1654,1322,1322,1441,1441,1696,1546,1683,1593,1669,1624,1426,1426,1321,1321,1639,1680,1425,1425,1305,1305,1545,1668,1608,1623,1667,1592,1638,1666,1320,1320,1652,1607,1409,1409,1304,1304,1288,1288,1664,1637,1395,1395,1335,1335,1622,1636,1394,1394,1319,1319,1606,1621,1392,1392,1137,1137,1137,1137,345,390,360,375,404,373,1047,-2751,-2767,-2783,1062,1121,1046,-2799,1077,-2815,1106,1061,789,789,1105,1104,263,355,310,340,325,354,352,262,339,324,1091,1076,1029,1090,1060,1075,833,833,788,788,1088,1028,818,818,803,803,561,561,531,531,816,771,546,546,289,274,288,258,-253,-317,-381,-446,-478,-509,1279,1279,-811,-1179,-1451,-1756,-1900,-2028,-2189,-2253,-2333,-2414,-2445,-2511,-2526,1313,1298,-2559,1041,1041,1040,1040,1025,1025,1024,1024,1022,1007,1021,991,1020,975,1019,959,687,687,1018,1017,671,671,655,655,1016,1015,639,639,758,758,623,623,757,607,756,591,755,575,754,559,543,543,1009,783,-575,-621,-685,-749,496,-590,750,749,734,748,974,989,1003,958,988,973,1002,942,987,957,972,1001,926,986,941,971,956,1000,910,985,925,999,894,970,-1071,-1087,-1102,1390,-1135,1436,1509,1451,1374,-1151,1405,1358,1480,1420,-1167,1507,1494,1389,1342,1465,1435,1450,1326,1505,1310,1493,1373,1479,1404,1492,1464,1419,428,443,472,397,736,526,464,464,486,457,442,471,484,482,1357,1449,1434,1478,1388,1491,1341,1490,1325,1489,1463,1403,1309,1477,1372,1448,1418,1433,1476,1356,1462,1387,-1439,1475,1340,1447,1402,1474,1324,1461,1371,1473,269,448,1432,1417,1308,1460,-1711,1459,-1727,1441,1099,1099,1446,1386,1431,1401,-1743,1289,1083,1083,1160,1160,1458,1445,1067,1067,1370,1457,1307,1430,1129,1129,1098,1098,268,432,267,416,266,400,-1887,1144,1187,1082,1173,1113,1186,1066,1050,1158,1128,1143,1172,1097,1171,1081,420,391,1157,1112,1170,1142,1127,1065,1169,1049,1156,1096,1141,1111,1155,1080,1126,1154,1064,1153,1140,1095,1048,-2159,1125,1110,1137,-2175,823,823,1139,1138,807,807,384,264,368,263,868,838,853,791,867,822,852,837,866,806,865,790,-2319,851,821,836,352,262,850,805,849,-2399,533,533,835,820,336,261,578,548,563,577,532,532,832,772,562,562,547,547,305,275,560,515,290,290,288,258];

fn pow43() -> &'static [f64] {
    static POW43: OnceLock<Vec<f64>> = OnceLock::new();
    POW43.get_or_init(|| (0..8208).map(|i| (i as f64).powf(4.0 / 3.0)).collect())
}

// ---------------------------------------------------------------- bit reader

struct Bs<'a> {
    buf: &'a [u8],
    pos: i64,
    limit: i64,
}

impl<'a> Bs<'a> {
    fn new(buf: &'a [u8]) -> Self {
        Bs { buf, pos: 0, limit: buf.len() as i64 * 8 }
    }
    fn get(&mut self, n: i64) -> i64 {
        if n == 0 {
            return 0;
        }
        let pos = self.pos;
        self.pos += n;
        if self.pos > self.limit {
            return 0;
        }
        let s = pos & 7;
        let mut shl = n + s;
        let mut p = (pos >> 3) as usize;
        let byte = |i: usize| -> i64 { self.buf.get(i).copied().unwrap_or(0) as i64 };
        let mut nxt = byte(p) & (255 >> s);
        p += 1;
        let mut cache: i64 = 0;
        while shl > 8 {
            shl -= 8;
            cache |= nxt << shl;
            nxt = byte(p);
            p += 1;
        }
        cache | (nxt >> (8 - shl))
    }
}

// ---------------------------------------------------------------- headers

fn hdr_valid(h: &[u8]) -> bool {
    h.len() >= 4
        && h[0] == 0xFF
        && ((h[1] & 0xF0) == 0xF0 || (h[1] & 0xFE) == 0xE2)
        && ((h[1] >> 1) & 3) != 0
        && (h[2] >> 4) != 15
        && ((h[2] >> 2) & 3) != 3
}

fn hdr_bitrate_kbps(h: &[u8]) -> i64 {
    const HALFRATE: [[[i64; 15]; 3]; 2] = [
        [
            [0, 4, 8, 12, 16, 20, 24, 28, 32, 40, 48, 56, 64, 72, 80],
            [0, 4, 8, 12, 16, 20, 24, 28, 32, 40, 48, 56, 64, 72, 80],
            [0, 16, 24, 28, 32, 40, 48, 56, 64, 72, 80, 88, 96, 112, 128],
        ],
        [
            [0, 16, 20, 24, 28, 32, 40, 48, 56, 64, 80, 96, 112, 128, 160],
            [0, 16, 24, 28, 32, 40, 48, 56, 64, 80, 96, 112, 128, 160, 192],
            [0, 16, 32, 48, 64, 80, 96, 112, 128, 144, 160, 176, 192, 208, 224],
        ],
    ];
    2 * HALFRATE[if h[1] & 8 != 0 { 1 } else { 0 }][(((h[1] >> 1) & 3) - 1) as usize]
        [(h[2] >> 4) as usize]
}

fn hdr_hz(h: &[u8]) -> i64 {
    [44100i64, 48000, 32000][((h[2] >> 2) & 3) as usize]
        >> (if h[1] & 8 != 0 { 0 } else { 1 })
        >> (if h[1] & 0x10 != 0 { 0 } else { 1 })
}

fn hdr_frame_bytes(h: &[u8]) -> i64 {
    let samples: i64 = if h[1] & 6 == 6 {
        384
    } else {
        1152 >> (if h[1] & 14 == 2 { 1 } else { 0 })
    };
    let mut fb = samples * hdr_bitrate_kbps(h) * 125 / hdr_hz(h);
    if h[1] & 6 == 6 {
        fb &= !3;
    }
    fb + if h[1] & 6 == 6 && h[2] & 2 != 0 {
        4
    } else if h[2] & 2 != 0 {
        1
    } else {
        0
    }
}

// ---------------------------------------------------------------- granule

#[derive(Clone)]
struct Gr {
    sfbtab: &'static [i32],
    part23: i64,
    big_values: i64,
    global_gain: i64,
    scalefac_compress: i64,
    block_type: i64,
    mixed: i64,
    n_long: i64,
    n_short: i64,
    table_select: [i64; 3],
    region_count: [i64; 3],
    subblock_gain: [i64; 3],
    preflag: i64,
    scalefac_scale: i64,
    count1_table: i64,
    scfsi: i64,
}

fn read_side_info(bs: &mut Bs, hdr: &[u8]) -> Option<(Vec<Gr>, i64)> {
    let mut grs: Vec<Gr> = Vec::new();
    let mpeg1 = hdr[1] & 8 != 0;
    let mono = hdr[3] & 0xC0 == 0xC0;
    let mut gr_count: i64 = if mono { 1 } else { 2 };
    let my_sr = ((hdr[2] >> 2) & 3) as i64
        + ((((hdr[1] >> 3) & 1) + ((hdr[1] >> 4) & 1)) as i64) * 3;
    let sr_idx = (my_sr - if my_sr != 0 { 1 } else { 0 }) as usize;
    let (main_data_begin, mut scfsi): (i64, i64);
    if mpeg1 {
        gr_count *= 2;
        main_data_begin = bs.get(9);
        scfsi = bs.get(7 + gr_count);
    } else {
        main_data_begin = bs.get(8 + gr_count) >> gr_count;
        scfsi = 0;
    }
    let mut part_sum: i64 = 0;
    for _ in 0..gr_count {
        if mono {
            scfsi <<= 4;
        }
        let part23 = bs.get(12);
        part_sum += part23;
        let big_values = bs.get(9);
        if big_values > 288 {
            return None;
        }
        let global_gain = bs.get(8);
        let scalefac_compress = bs.get(if mpeg1 { 4 } else { 9 });
        let mut gr = Gr {
            sfbtab: SCF_LONG[sr_idx],
            part23,
            big_values,
            global_gain,
            scalefac_compress,
            block_type: 0,
            mixed: 0,
            n_long: 22,
            n_short: 0,
            table_select: [0; 3],
            region_count: [0; 3],
            subblock_gain: [0; 3],
            preflag: 0,
            scalefac_scale: 0,
            count1_table: 0,
            scfsi: 0,
        };
        let tables: i64;
        if bs.get(1) != 0 {
            gr.block_type = bs.get(2);
            if gr.block_type == 0 {
                return None;
            }
            gr.mixed = bs.get(1);
            gr.region_count = [7, 255, 255];
            if gr.block_type == 2 {
                scfsi &= 0x0F0F;
                if gr.mixed == 0 {
                    gr.region_count[0] = 8;
                    gr.sfbtab = SCF_SHORT[sr_idx];
                    gr.n_long = 0;
                    gr.n_short = 39;
                } else {
                    gr.sfbtab = SCF_MIXED[sr_idx];
                    gr.n_long = if mpeg1 { 8 } else { 6 };
                    gr.n_short = 30;
                }
            }
            tables = bs.get(10) << 5;
            gr.subblock_gain = [bs.get(3), bs.get(3), bs.get(3)];
        } else {
            gr.block_type = 0;
            gr.mixed = 0;
            tables = bs.get(15);
            gr.region_count = [bs.get(4), bs.get(3), 255];
        }
        gr.table_select = [tables >> 10, (tables >> 5) & 31, tables & 31];
        gr.preflag = if mpeg1 {
            bs.get(1)
        } else if gr.scalefac_compress >= 500 {
            1
        } else {
            0
        };
        gr.scalefac_scale = bs.get(1);
        gr.count1_table = bs.get(1);
        gr.scfsi = (scfsi >> 12) & 15;
        scfsi <<= 4;
        grs.push(gr);
    }
    if part_sum + bs.pos > bs.limit + main_data_begin * 8 {
        return None;
    }
    Some((grs, main_data_begin))
}

static SCF_PARTITIONS: [[i32; 28]; 3] = [
    [6, 5, 5, 5, 6, 5, 5, 5, 6, 5, 7, 3, 11, 10, 0, 0, 7, 7, 7, 0, 6, 6, 6, 3, 8, 8, 5, 0],
    [8, 9, 6, 12, 6, 9, 9, 9, 6, 9, 12, 6, 15, 18, 0, 0, 6, 15, 12, 0, 6, 12, 9, 6, 6, 18, 9, 0],
    [9, 9, 6, 12, 9, 9, 9, 9, 9, 9, 12, 6, 18, 18, 0, 0, 12, 12, 12, 0, 12, 9, 9, 6, 15, 12, 9, 0],
];

fn decode_scalefactors(
    hdr: &[u8],
    ist_pos: &mut [i64; 40],
    bs: &mut Bs,
    gr: &Gr,
    ch: usize,
) -> [f64; 40] {
    let part_row = &SCF_PARTITIONS
        [(if gr.n_short != 0 { 1 } else { 0 }) + (if gr.n_long == 0 { 1 } else { 0 })];
    let mpeg1 = hdr[1] & 8 != 0;
    let mut scfsi = gr.scfsi;
    let mut part: &[i32] = part_row;
    let mut scf_size = [0i64; 4];
    if mpeg1 {
        let p = [0i64, 1, 2, 3, 12, 5, 6, 7, 9, 10, 11, 13, 14, 15, 18, 19]
            [gr.scalefac_compress as usize];
        scf_size = [p >> 2, p >> 2, p & 3, p & 3];
    } else {
        let g_mod = [5i64, 5, 4, 4, 5, 5, 4, 1, 4, 3, 1, 1, 5, 6, 6, 1, 4, 4, 4, 1, 4, 3, 1, 1];
        let ist: i64 = if hdr[3] & 0x10 != 0 && ch != 0 { 1 } else { 0 };
        let mut sfc = gr.scalefac_compress >> ist;
        let mut k = (ist * 12) as usize;
        while sfc >= 0 {
            if k + 3 >= g_mod.len() {
                break; // corrupt only; Python raises IndexError
            }
            let mut modprod: i64 = 1;
            for i in [3usize, 2, 1, 0] {
                scf_size[i] = sfc / modprod % g_mod[k + i];
                modprod *= g_mod[k + i];
            }
            sfc -= modprod;
            k += 4;
        }
        // minimp3: scf_partition += k after loop.
        part = if k < part_row.len() { &part_row[k..] } else { &[] };
        scfsi = -16;
    }
    let mut iscf = [0i64; 40];
    let mut off: usize = 0;
    let mut s = scfsi;
    for i in 0..4 {
        if i >= part.len() || part[i] == 0 {
            break;
        }
        let cnt = part[i] as usize;
        if s & 8 != 0 {
            for k2 in 0..cnt {
                if off + k2 < 40 {
                    iscf[off + k2] = ist_pos[off + k2];
                }
            }
        } else {
            let bits = scf_size[i];
            if bits == 0 {
                for k2 in 0..cnt {
                    if off + k2 < 40 {
                        iscf[off + k2] = 0;
                        ist_pos[off + k2] = 0;
                    }
                }
            } else {
                let max_scf = if s < 0 { (1i64 << bits) - 1 } else { -1 };
                for k2 in 0..cnt {
                    let v = bs.get(bits);
                    if off + k2 < 40 {
                        ist_pos[off + k2] = if v == max_scf { 255 } else { v };
                        iscf[off + k2] = v;
                    }
                }
            }
        }
        off += cnt;
        s *= 2;
    }
    let scf_shift = gr.scalefac_scale + 1;
    if gr.n_short != 0 {
        let sh = 3 - scf_shift;
        let mut i = 0i64;
        while i < gr.n_short {
            for w in 0..3usize {
                let idx = (gr.n_long + i) as usize + w;
                if idx < 40 {
                    iscf[idx] = (iscf[idx] + (gr.subblock_gain[w] << sh)) & 0xFF;
                }
            }
            i += 3;
        }
    } else if gr.preflag != 0 {
        for (i, v) in [1i64, 1, 1, 1, 2, 2, 3, 3, 3, 2].iter().enumerate() {
            iscf[11 + i] = (iscf[11 + i] + v) & 0xFF;
        }
    }
    let ms = hdr[3] & 0xE0 == 0x60;
    let gain_exp = gr.global_gain - 4 - 210 - if ms { 2 } else { 0 };
    let gain = 2048.0 * 2.0f64.powf(-((44 - gain_exp) as f64) / 4.0);
    let mut scf = [0.0f64; 40];
    for i in 0..(gr.n_long + gr.n_short) as usize {
        scf[i] = gain * 2.0f64.powf(-((iscf[i] << scf_shift) as f64) / 4.0);
    }
    scf
}

// ---------------------------------------------------------------- Huffman

/// dst flat grbuf; base channel offset. Returns highest
/// nonzero index in granule (-1 when none).
fn huffman(dst: &mut [f64], base: usize, bs: &mut Bs, gr: &Gr, scf: &[f64; 40], limit: i64) -> i64 {
    let buf = bs.buf;
    let end = (bs.limit / 8) as usize;
    let mut next_ptr = (bs.pos / 8) as usize;
    let mut cache: u32 = 0;
    for pf in 0..4 {
        let b = if next_ptr + pf < end {
            buf.get(next_ptr + pf).copied().unwrap_or(0)
        } else {
            0
        };
        cache = (cache << 8) | b as u32;
    }
    cache <<= (bs.pos & 7) as u32;
    next_ptr += 4;
    let mut sh: i64 = (bs.pos & 7) - 8;
    let mut big = gr.big_values;
    let sfb = gr.sfbtab;
    let mut sfb_i: usize = 0;
    let mut scf_i: usize = 0;
    let mut ireg: usize = 0;
    let mut d: usize = base;
    let mut hi: i64 = -1;
    let mut one: f64 = 0.0;
    let pow43 = pow43();
    // Python: cache >> (32 - w); w == 0 shifts by 32 -> 0.
    let shr32 = |c: u32, w: i64| -> u32 {
        if w <= 0 {
            0
        } else if w >= 32 {
            c
        } else {
            c >> (32 - w) as u32
        }
    };
    while big > 0 && next_ptr as i64 * 8 - 24 + sh <= limit {
        let tab_num = gr.table_select[ireg] as usize;
        let mut sfb_cnt = gr.region_count[ireg];
        ireg += 1;
        let codebook = TABINDEX[tab_num] as i64;
        let linbits = LINBITS[tab_num] as i64;
        loop {
            let npairs = sfb.get(sfb_i).copied().unwrap_or(0) as i64 / 2;
            sfb_i += 1;
            let pairs = if big < npairs { big } else { npairs };
            one = scf.get(scf_i).copied().unwrap_or(0.0);
            scf_i += 1;
            for _ in 0..pairs {
                if next_ptr as i64 * 8 - 24 + sh > limit {
                    break;
                }
                let mut w: i64 = 5;
                let mut leaf = TABS
                    .get((codebook + shr32(cache, w) as i64) as usize)
                    .copied()
                    .unwrap_or(0);
                while leaf < 0 {
                    cache <<= w as u32;
                    sh += w;
                    w = (leaf & 7) as i64;
                    leaf = TABS
                        .get((codebook + shr32(cache, w) as i64 - (leaf >> 3) as i64) as usize)
                        .copied()
                        .unwrap_or(0);
                }
                cache <<= (leaf >> 8) as u32;
                sh += (leaf >> 8) as i64;
                for _j in 0..2 {
                    let mut lsb = (leaf & 0x0F) as i64;
                    if lsb == 15 && linbits != 0 {
                        lsb += shr32(cache, linbits) as i64;
                        cache <<= linbits as u32;
                        sh += linbits;
                        while sh >= 0 && next_ptr < end {
                            cache |= (buf.get(next_ptr).copied().unwrap_or(0) as u32)
                                << sh as u32;
                            next_ptr += 1;
                            sh -= 8;
                        }
                        let v = one * pow43.get(lsb as usize).copied().unwrap_or(0.0);
                        if d < dst.len() {
                            dst[d] = if cache >> 31 != 0 { -v } else { v };
                        }
                    } else {
                        let v = pow43.get(lsb as usize).copied().unwrap_or(0.0) * one;
                        if d < dst.len() {
                            dst[d] = if lsb != 0 && cache >> 31 != 0 { -v } else { v };
                        }
                    }
                    if d < dst.len() && dst[d] != 0.0 {
                        hi = (d - base) as i64;
                    }
                    d += 1;
                    if lsb != 0 {
                        cache <<= 1;
                        sh += 1;
                    }
                    leaf >>= 4;
                }
                while sh >= 0 && next_ptr < end {
                    cache |= (buf.get(next_ptr).copied().unwrap_or(0) as u32) << sh as u32;
                    next_ptr += 1;
                    sh -= 8;
                }
            }
            big -= npairs;
            sfb_cnt -= 1;
            if big <= 0 || sfb_cnt < 0 {
                break;
            }
        }
    }
    // count1 region
    let mut npairs: i64 = 1 - big;
    let codebook1: &[i32] = if gr.count1_table != 0 { TAB33 } else { TAB32 };
    loop {
        let mut leaf = codebook1[(cache >> 28) as usize];
        if leaf & 8 == 0 {
            let idx = (leaf >> 3) as i64 + shr32(cache << 4, (leaf & 3) as i64) as i64;
            leaf = codebook1.get(idx as usize).copied().unwrap_or(0);
        }
        cache <<= (leaf & 7) as u32;
        sh += (leaf & 7) as i64;
        if next_ptr as i64 * 8 - 24 + sh > limit {
            break;
        }
        for s in 0..4usize {
            if s % 2 == 0 {
                npairs -= 1;
                if npairs == 0 {
                    if sfb_i >= sfb.len() {
                        bs.pos = limit;
                        return hi;
                    }
                    npairs = sfb[sfb_i] as i64 / 2;
                    sfb_i += 1;
                    if npairs == 0 {
                        bs.pos = limit;
                        return hi;
                    }
                    one = scf.get(scf_i).copied().unwrap_or(0.0);
                    scf_i += 1;
                }
            }
            if leaf & (128 >> s) != 0 {
                if d + s < dst.len() {
                    dst[d + s] = if cache >> 31 != 0 { -one } else { one };
                }
                hi = (d + s - base) as i64;
                cache <<= 1;
                sh += 1;
            }
        }
        while sh >= 0 && next_ptr < end {
            cache |= (buf.get(next_ptr).copied().unwrap_or(0) as u32) << sh as u32;
            next_ptr += 1;
            sh -= 8;
        }
        d += 4;
        if d - base >= 576 {
            break;
        }
    }
    bs.pos = limit;
    hi
}

// ---------------------------------------------------------------- IMDCT

fn reorder(grbuf: &mut [f64], base: usize, sfb: &[i32]) {
    let mut src = base;
    let mut out: Vec<f64> = Vec::new();
    let mut i: usize = 0;
    while i < sfb.len() && sfb[i] != 0 {
        let length = sfb[i] as usize;
        for k in 0..length {
            out.push(grbuf.get(src + k).copied().unwrap_or(0.0));
            out.push(grbuf.get(src + length + k).copied().unwrap_or(0.0));
            out.push(grbuf.get(src + 2 * length + k).copied().unwrap_or(0.0));
        }
        src += 3 * length;
        i += 3;
    }
    for (j, v) in out.iter().enumerate() {
        if base + j < grbuf.len() {
            grbuf[base + j] = *v;
        }
    }
}

const AA0: [f64; 8] = [
    0.85749293, 0.88174200, 0.94962865, 0.98331459, 0.99551782, 0.99916056, 0.99989920, 0.99999316,
];
const AA1: [f64; 8] = [
    0.51449576, 0.47173197, 0.31337745, 0.18191320, 0.09457419, 0.04096558, 0.01419856, 0.00369997,
];

fn antialias(grbuf: &mut [f64], base: usize, nbands: i64) {
    let mut g = base;
    for _ in 0..nbands.max(0) {
        for i in 0..8 {
            let u = grbuf[g + 18 + i];
            let d = grbuf[g + 17 - i];
            grbuf[g + 18 + i] = u * AA0[i] - d * AA1[i];
            grbuf[g + 17 - i] = u * AA1[i] + d * AA0[i];
        }
        g += 18;
    }
}

fn dct3_9(y: &mut [f64; 9]) {
    let (mut s0, mut s2, mut s4, mut s6, mut s8) = (y[0], y[2], y[4], y[6], y[8]);
    let t0 = s0 + s6 * 0.5;
    s0 -= s6;
    let t4 = (s4 + s2) * 0.93969262;
    let t2 = (s8 + s2) * 0.76604444;
    s6 = (s4 - s8) * 0.17364818;
    s4 += s8 - s2;
    s2 = s0 - s4 * 0.5;
    y[4] = s4 + s0;
    s8 = t0 - t2 + s6;
    s0 = t0 - t4 + t2;
    s4 = t0 + t4 - s6;
    let (mut s1, mut s3, mut s5, mut s7) = (y[1], y[3], y[5], y[7]);
    s3 *= 0.86602540;
    let t0 = (s5 + s1) * 0.98480775;
    let t4 = (s5 - s7) * 0.34202014;
    let t2 = (s1 + s7) * 0.64278761;
    s1 = (s1 - s5 - s7) * 0.86602540;
    s5 = t0 - s3 - t2;
    s7 = t4 - s3 - t0;
    s3 = t4 + s3 - t2;
    y[0] = s4 - s7;
    y[1] = s2 + s1;
    y[2] = s0 - s3;
    y[3] = s8 + s5;
    y[5] = s8 - s5;
    y[6] = s0 + s3;
    y[7] = s2 - s1;
    y[8] = s4 + s7;
}

const TWID9: [f64; 18] = [
    0.73727734, 0.79335334, 0.84339145, 0.88701083, 0.92387953, 0.95371695, 0.97629601, 0.99144486,
    0.99904822, 0.67559021, 0.60876143, 0.53729961, 0.46174861, 0.38268343, 0.30070580, 0.21643961,
    0.13052619, 0.04361938,
];
const MDCT_WIN: [[f64; 18]; 2] = [
    [
        0.99904822, 0.99144486, 0.97629601, 0.95371695, 0.92387953, 0.88701083, 0.84339145,
        0.79335334, 0.73727734, 0.04361938, 0.13052619, 0.21643961, 0.30070580, 0.38268343,
        0.46174861, 0.53729961, 0.60876143, 0.67559021,
    ],
    [
        1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 0.99144486, 0.92387953, 0.79335334, 0.0, 0.0, 0.0, 0.0, 0.0,
        0.0, 0.13052619, 0.38268343, 0.60876143,
    ],
];

fn imdct36(
    grbuf: &mut [f64],
    base: usize,
    overlap: &mut [f64],
    obase: usize,
    window: &[f64; 18],
    nbands: usize,
) {
    let (mut g, mut o) = (base, obase);
    for _ in 0..nbands {
        let mut co = [0.0f64; 9];
        let mut si = [0.0f64; 9];
        co[0] = -grbuf[g];
        si[0] = grbuf[g + 17];
        for i in 0..4 {
            si[8 - 2 * i] = grbuf[g + 4 * i + 1] - grbuf[g + 4 * i + 2];
            co[1 + 2 * i] = grbuf[g + 4 * i + 1] + grbuf[g + 4 * i + 2];
            si[7 - 2 * i] = grbuf[g + 4 * i + 4] - grbuf[g + 4 * i + 3];
            co[2 + 2 * i] = -(grbuf[g + 4 * i + 3] + grbuf[g + 4 * i + 4]);
        }
        dct3_9(&mut co);
        dct3_9(&mut si);
        si[1] = -si[1];
        si[3] = -si[3];
        si[5] = -si[5];
        si[7] = -si[7];
        for i in 0..9 {
            let ovl = overlap[o + i];
            let sm = co[i] * TWID9[9 + i] + si[i] * TWID9[i];
            overlap[o + i] = co[i] * TWID9[i] - si[i] * TWID9[9 + i];
            grbuf[g + i] = ovl * window[i] - sm * window[9 + i];
            grbuf[g + 17 - i] = ovl * window[9 + i] + sm * window[i];
        }
        g += 18;
        o += 9;
    }
}

const TWID3: [f64; 6] = [0.79335334, 0.92387953, 0.99144486, 0.60876143, 0.38268343, 0.13052619];

fn idct3(x0: f64, x1: f64, x2: f64) -> [f64; 3] {
    let m1 = x1 * 0.86602540;
    let a1 = x0 - x2 * 0.5;
    [a1 + m1, x0 + x2, a1 - m1]
}

fn imdct12(x: &[f64], dst: &mut [f64], dbase: usize, overlap: &mut [f64], obase: usize) {
    // x is a slice starting at the window's first sample; dst
    // and overlap may be the same underlying buffer in the
    // Python original only via distinct lists (grbuf vs
    // overlap), except the third call writes dst=overlap.
    // Callers pass separate buffers or handle via temp copy.
    let co = idct3(-x[0], x[6] + x[3], x[12] + x[9]);
    let mut si = idct3(x[15], x[12] - x[9], x[6] - x[3]);
    si[1] = -si[1];
    for i in 0..3 {
        let ovl = overlap[obase + i];
        let sm = co[i] * TWID3[3 + i] + si[i] * TWID3[i];
        overlap[obase + i] = co[i] * TWID3[i] - si[i] * TWID3[3 + i];
        dst[dbase + i] = ovl * TWID3[2 - i] - sm * TWID3[5 - i];
        dst[dbase + 5 - i] = ovl * TWID3[5 - i] + sm * TWID3[2 - i];
    }
}

fn imdct_short(grbuf: &mut [f64], base: usize, overlap: &mut [f64], obase: usize, nbands: usize) {
    let (mut g, mut o) = (base, obase);
    for _ in 0..nbands {
        let mut tmp = [0.0f64; 18];
        tmp.copy_from_slice(&grbuf[g..g + 18]);
        grbuf[g..g + 6].copy_from_slice(&overlap[o..o + 6]);
        imdct12(&tmp, grbuf, g + 6, overlap, o + 6);
        imdct12(&tmp[1..], grbuf, g + 12, overlap, o + 6);
        // Python: imdct12(tmp[2:], overlap, o, overlap, o+6) —
        // dst and overlap are the same list; reads of
        // overlap[o+6+i] happen before writes to overlap[o+i]
        // / overlap[o+5-i], which never touch o+6..o+9, so a
        // temp copy of the overlap tail is exact.
        let mut ovl_tail = [0.0f64; 9];
        ovl_tail.copy_from_slice(&overlap[o..o + 9]);
        let mut dst_tmp = ovl_tail;
        imdct12(&tmp[2..], &mut dst_tmp, 0, &mut ovl_tail, 6);
        overlap[o..o + 9].copy_from_slice(&ovl_tail);
        overlap[o..o + 6].copy_from_slice(&dst_tmp[0..6]);
        g += 18;
        o += 9;
    }
}

fn imdct_gr(
    grbuf: &mut [f64],
    base: usize,
    overlap: &mut [f64],
    obase: usize,
    block_type: i64,
    n_long_bands: usize,
) {
    let (mut g, mut o) = (base, obase);
    if n_long_bands != 0 {
        imdct36(grbuf, g, overlap, o, &MDCT_WIN[0], n_long_bands);
        g += 18 * n_long_bands;
        o += 9 * n_long_bands;
    }
    if block_type == 2 {
        imdct_short(grbuf, g, overlap, o, 32 - n_long_bands);
    } else {
        imdct36(
            grbuf,
            g,
            overlap,
            o,
            &MDCT_WIN[if block_type == 3 { 1 } else { 0 }],
            32 - n_long_bands,
        );
    }
}

// ---------------------------------------------------------------- polyphase

const G_SEC: [f64; 24] = [
    10.19000816, 0.50060302, 0.50241929, 3.40760851, 0.50547093, 0.52249861, 2.05778098,
    0.51544732, 0.56694406, 1.48416460, 0.53104258, 0.64682180, 1.16943991, 0.55310392,
    0.78815460, 0.97256821, 0.58293498, 1.06067765, 0.83934963, 0.62250412, 1.72244716,
    0.74453628, 0.67480832, 5.10114861,
];

fn dct_ii(grbuf: &mut [f64], base: usize, n: usize) {
    for k in 0..n {
        let y = base + k;
        let mut t = [0.0f64; 32];
        for i in 0..8 {
            let x0 = grbuf[y + i * 18];
            let x1 = grbuf[y + (15 - i) * 18];
            let x2 = grbuf[y + (16 + i) * 18];
            let x3 = grbuf[y + (31 - i) * 18];
            let t0 = x0 + x3;
            let t1 = x1 + x2;
            let t2 = (x1 - x2) * G_SEC[3 * i];
            let t3 = (x0 - x3) * G_SEC[3 * i + 1];
            t[i] = t0 + t1;
            t[8 + i] = (t0 - t1) * G_SEC[3 * i + 2];
            t[16 + i] = t3 + t2;
            t[24 + i] = (t3 - t2) * G_SEC[3 * i + 2];
        }
        for r in 0..4 {
            let ro = r * 8;
            let (mut x0, mut x1, mut x2, mut x3, mut x4, mut x5, mut x6, mut x7) = (
                t[ro], t[ro + 1], t[ro + 2], t[ro + 3], t[ro + 4], t[ro + 5], t[ro + 6], t[ro + 7],
            );
            let mut xt = x0 - x7;
            x0 += x7;
            x7 = x1 - x6;
            x1 += x6;
            x6 = x2 - x5;
            x2 += x5;
            x5 = x3 - x4;
            x3 += x4;
            x4 = x0 - x3;
            x0 += x3;
            x3 = x1 - x2;
            x1 += x2;
            t[ro] = x0 + x1;
            t[ro + 4] = (x0 - x1) * 0.70710677;
            x5 = x5 + x6;
            x6 = (x6 + x7) * 0.70710677;
            x7 = x7 + xt;
            x3 = (x3 + x4) * 0.70710677;
            x5 -= x7 * 0.198912367;
            x7 += x5 * 0.382683432;
            x5 -= x7 * 0.198912367;
            x0 = xt - x6;
            xt += x6;
            t[ro + 1] = (xt + x7) * 0.50979561;
            t[ro + 2] = (x4 + x3) * 0.54119611;
            t[ro + 3] = (x0 - x5) * 0.60134488;
            t[ro + 5] = (x0 + x5) * 0.89997619;
            t[ro + 6] = (x4 - x3) * 1.30656302;
            t[ro + 7] = (xt - x7) * 2.56291556;
        }
        let mut yy = y;
        for i in 0..7 {
            grbuf[yy] = t[i];
            grbuf[yy + 18] = t[16 + i] + t[24 + i] + t[24 + i + 1];
            grbuf[yy + 36] = t[8 + i] + t[8 + i + 1];
            grbuf[yy + 54] = t[16 + i + 1] + t[24 + i] + t[24 + i + 1];
            yy += 72;
        }
        grbuf[yy] = t[7];
        grbuf[yy + 18] = t[16 + 7] + t[24 + 7];
        grbuf[yy + 36] = t[8 + 7];
        grbuf[yy + 54] = t[24 + 7];
    }
}

const SCALE: f64 = 1.0 / 32768.0;

fn synth_pair(pcm: &mut [f64], pbase: usize, nch: usize, z: &[f64], zbase_in: usize) {
    let zbase = zbase_in;
    let mut a = (z[zbase + 14 * 64] - z[zbase]) * 29.0;
    a += (z[zbase + 64] + z[zbase + 13 * 64]) * 213.0;
    a += (z[zbase + 12 * 64] - z[zbase + 2 * 64]) * 459.0;
    a += (z[zbase + 3 * 64] + z[zbase + 11 * 64]) * 2037.0;
    a += (z[zbase + 10 * 64] - z[zbase + 4 * 64]) * 5153.0;
    a += (z[zbase + 5 * 64] + z[zbase + 9 * 64]) * 6574.0;
    a += (z[zbase + 8 * 64] - z[zbase + 6 * 64]) * 37489.0;
    a += z[zbase + 7 * 64] * 75038.0;
    pcm[pbase] = a * SCALE;
    let zbase = zbase + 2;
    let mut a = z[zbase + 14 * 64] * 104.0;
    a += z[zbase + 12 * 64] * 1567.0;
    a += z[zbase + 10 * 64] * 9727.0;
    a += z[zbase + 8 * 64] * 64019.0;
    a += z[zbase + 6 * 64] * -9975.0;
    a += z[zbase + 4 * 64] * -45.0;
    a += z[zbase + 2 * 64] * 146.0;
    a += z[zbase] * -5.0;
    pcm[pbase + 16 * nch] = a * SCALE;
}

fn synth(
    grbuf: &[f64],
    gbase: usize,
    pcm: &mut [f64],
    pbase: usize,
    nch: usize,
    lins: &mut [f64],
    lbase: usize,
) {
    let xl = gbase;
    let xr = gbase + 576 * (nch - 1);
    let dstl = pbase;
    let dstr = pbase + (nch - 1);
    let zlin = lbase + 15 * 64;
    let mut w: usize = 0;
    let win = SYNTH_WIN;
    lins[zlin + 60] = grbuf[xl + 18 * 16];
    lins[zlin + 61] = grbuf[xr + 18 * 16];
    lins[zlin + 62] = grbuf[xl];
    lins[zlin + 63] = grbuf[xr];
    lins[zlin + 124] = grbuf[xl + 1 + 18 * 16];
    lins[zlin + 125] = grbuf[xr + 1 + 18 * 16];
    lins[zlin + 126] = grbuf[xl + 1];
    lins[zlin + 127] = grbuf[xr + 1];
    synth_pair(pcm, dstr, nch, lins, lbase + 61);
    synth_pair(pcm, dstr + 32 * nch, nch, lins, lbase + 125);
    synth_pair(pcm, dstl, nch, lins, lbase + 60);
    synth_pair(pcm, dstl + 32 * nch, nch, lins, lbase + 124);
    for i in (0..=14i64).rev() {
        let iu = i as usize;
        lins[zlin + 4 * iu] = grbuf[xl + 18 * (31 - iu)];
        lins[zlin + 4 * iu + 1] = grbuf[xr + 18 * (31 - iu)];
        lins[zlin + 4 * iu + 2] = grbuf[xl + 1 + 18 * (31 - iu)];
        lins[zlin + 4 * iu + 3] = grbuf[xr + 1 + 18 * (31 - iu)];
        lins[zlin + 4 * (iu + 16)] = grbuf[xl + 1 + 18 * (1 + iu)];
        lins[zlin + 4 * (iu + 16) + 1] = grbuf[xr + 1 + 18 * (1 + iu)];
        lins[(zlin as i64 + 4 * (i - 16) + 2) as usize] = grbuf[xl + 18 * (1 + iu)];
        lins[(zlin as i64 + 4 * (i - 16) + 3) as usize] = grbuf[xr + 18 * (1 + iu)];
        let (mut a0, mut a1, mut a2, mut a3) = (0.0f64, 0.0f64, 0.0f64, 0.0f64);
        let (mut b0, mut b1, mut b2, mut b3) = (0.0f64, 0.0f64, 0.0f64, 0.0f64);
        let base4 = zlin + 4 * iu;
        for (kk, kind) in [0i64, 2, 1, 2, 1, 2, 1, 2].iter().enumerate() {
            let w0 = win[w];
            let w1 = win[w + 1];
            w += 2;
            let vz = base4 - kk * 64;
            let vy = base4 - (15 - kk) * 64;
            let (z0, z1, z2, z3) = (lins[vz], lins[vz + 1], lins[vz + 2], lins[vz + 3]);
            let (y0, y1, y2, y3) = (lins[vy], lins[vy + 1], lins[vy + 2], lins[vy + 3]);
            b0 += z0 * w1 + y0 * w0;
            b1 += z1 * w1 + y1 * w0;
            b2 += z2 * w1 + y2 * w0;
            b3 += z3 * w1 + y3 * w0;
            if *kind == 2 {
                a0 += y0 * w1 - z0 * w0;
                a1 += y1 * w1 - z1 * w0;
                a2 += y2 * w1 - z2 * w0;
                a3 += y3 * w1 - z3 * w0;
            } else {
                a0 += z0 * w0 - y0 * w1;
                a1 += z1 * w0 - y1 * w1;
                a2 += z2 * w0 - y2 * w1;
                a3 += z3 * w0 - y3 * w1;
            }
        }
        pcm[dstr + (15 - iu) * nch] = a1 * SCALE;
        pcm[dstr + (17 + iu) * nch] = b1 * SCALE;
        pcm[dstl + (15 - iu) * nch] = a0 * SCALE;
        pcm[dstl + (17 + iu) * nch] = b0 * SCALE;
        pcm[dstr + (47 - iu) * nch] = a3 * SCALE;
        pcm[dstr + (49 + iu) * nch] = b3 * SCALE;
        pcm[dstl + (47 - iu) * nch] = a2 * SCALE;
        pcm[dstl + (49 + iu) * nch] = b2 * SCALE;
    }
}

// ---------------------------------------------------------------- scan/probe

struct Mp3Info {
    sample_rate: i64,
    channels: usize,
    mpeg_version: &'static str, // "1", "2", or "2.5"
    frames: i64,                // scanned frames incl. Xing frame
    samples_per_frame: i64,     // per channel: 1152 or 576
    frame_offsets: Vec<usize>,
    bitrates_kbps: BTreeMap<i64, i64>,
    modes: BTreeMap<i64, i64>,
    joint_frames: i64,
    ms_frames: i64,
    intensity_frames: i64,
    crc_frames: i64,
    xing_present: bool,
    encoder_delay: Option<i64>,   // LAME tag, samples/channel
    encoder_padding: Option<i64>, // LAME tag, samples/channel
    fallback_reason: Option<String>,
    truncated_bytes: i64,
    skipped_bytes: i64,
}

impl Mp3Info {
    fn format_name(&self) -> String {
        format!("mp3-mpeg{}-layer3", self.mpeg_version)
    }
    /// Samples/channel skipped at the start so output aligns
    /// with FFmpeg: Xing frame + LAME encoder delay + 529
    /// decoder delay. Without a LAME tag only the Xing frame
    /// itself is skipped; the remaining offset is stated in
    /// discards, not guessed.
    fn delay_trim_samples(&self) -> i64 {
        if let Some(delay) = self.encoder_delay {
            (if self.xing_present { self.samples_per_frame } else { 0 }) + delay + 529
        } else if self.xing_present {
            self.samples_per_frame
        } else {
            0
        }
    }
    fn valid_samples(&self) -> i64 {
        let total = self.frames * self.samples_per_frame;
        if self.encoder_delay.is_some() {
            if let Some(padding) = self.encoder_padding {
                let end_trim = (padding - 529).max(0);
                return (total - self.delay_trim_samples() - end_trim).max(0);
            }
        }
        (total - self.delay_trim_samples()).max(0)
    }
    fn duration_sec(&self) -> f64 {
        if self.sample_rate != 0 {
            self.valid_samples() as f64 / self.sample_rate as f64
        } else {
            0.0
        }
    }
    fn bitrate_mode(&self) -> &'static str {
        if self.bitrates_kbps.len() <= 1 { "CBR" } else { "VBR" }
    }
}

struct Mp3Stats {
    frames_decoded: i64,
    skipped_frames_reservoir: i64,
    main_data_begin_sum: i64,
    main_data_begin_max: i64,
    reservoir_bytes_used_sum: i64,
    block_types: BTreeMap<i64, i64>,
    hi_counts: [i64; 576],
}

impl Default for Mp3Stats {
    fn default() -> Self {
        Mp3Stats {
            frames_decoded: 0,
            skipped_frames_reservoir: 0,
            main_data_begin_sum: 0,
            main_data_begin_max: 0,
            reservoir_bytes_used_sum: 0,
            block_types: BTreeMap::new(),
            hi_counts: [0; 576],
        }
    }
}

impl Mp3Stats {
    fn bandwidth_hz(&self, info: &Mp3Info, quantile: f64) -> Option<f64> {
        let total: i64 = self.hi_counts.iter().sum();
        if total == 0 {
            return None;
        }
        let target = quantile * total as f64;
        let mut seen: i64 = 0;
        for (hi, count) in self.hi_counts.iter().enumerate() {
            seen += count;
            if seen as f64 >= target {
                // Spectral line hi of 576 -> fraction of Nyquist.
                return Some(round_to(
                    (hi + 1) as f64 / 576.0 * info.sample_rate as f64 / 2.0,
                    1,
                ));
            }
        }
        Some(round_to(info.sample_rate as f64 / 2.0, 1))
    }
}

fn id3v2_len(data: &[u8]) -> usize {
    if data.len() > 10
        && &data[0..3] == b"ID3"
        && data[6..10].iter().all(|b| *b < 0x80)
    {
        let size = (((data[6] & 0x7F) as usize) << 21)
            | (((data[7] & 0x7F) as usize) << 14)
            | (((data[8] & 0x7F) as usize) << 7)
            | ((data[9] & 0x7F) as usize);
        return 10 + size + if data[5] & 0x10 != 0 { 10 } else { 0 };
    }
    0
}

fn parse_xing_lame(frame: &[u8], hdr: &[u8], info: &mut Mp3Info) {
    let mono = hdr[3] & 0xC0 == 0xC0;
    let mpeg1 = hdr[1] & 8 != 0;
    let offset = if mpeg1 {
        if mono { 21 } else { 36 }
    } else if mono {
        13
    } else {
        21
    };
    if frame.len() < offset + 4
        || (&frame[offset..offset + 4] != b"Xing" && &frame[offset..offset + 4] != b"Info")
    {
        return;
    }
    info.xing_present = true;
    if frame.len() < offset + 8 {
        return;
    }
    let flags = u32::from_be_bytes([
        frame[offset + 4],
        frame[offset + 5],
        frame[offset + 6],
        frame[offset + 7],
    ]);
    let mut pos = offset + 8;
    if flags & 1 != 0 {
        pos += 4; // frame count (excludes Xing frame)
    }
    if flags & 2 != 0 {
        pos += 4; // byte count
    }
    if flags & 4 != 0 {
        pos += 100; // TOC
    }
    if flags & 8 != 0 {
        pos += 4; // quality
    }
    if pos + 36 <= frame.len() {
        let tag = &frame[pos..pos + 36];
        let delay = ((tag[21] as i64) << 4) | ((tag[22] as i64) >> 4);
        let padding = (((tag[22] & 0x0F) as i64) << 8) | tag[23] as i64;
        // Plausible LAME/Lavc tag only; otherwise unknown.
        if delay <= 4095 && padding <= 4095 && (delay != 0 || padding != 0) {
            info.encoder_delay = Some(delay);
            info.encoder_padding = Some(padding);
        }
    }
}

/// OPEN/PROBE by header scan. None when the file does not
/// start (after ID3v2) with MPEG audio sync. Fallback
/// variants return info with fallback_reason set.
fn scan_mp3_bytes(data: &[u8]) -> Option<Mp3Info> {
    let mut pos = id3v2_len(data);
    if pos + 4 > data.len() || !hdr_valid(&data[pos..pos + 4]) {
        return None;
    }
    let mut info: Option<Mp3Info> = None;
    let mut offsets: Vec<usize> = Vec::new();
    let n = data.len();
    while pos + 4 <= n {
        if &data[pos..pos + 3] == b"TAG" && n - pos <= 128 {
            break; // ID3v1 trailer
        }
        let hdr = &data[pos..pos + 4];
        if !hdr_valid(hdr) {
            match data[pos + 1..].iter().position(|b| *b == 0xFF) {
                None => break,
                Some(rel) => {
                    let nxt = pos + 1 + rel;
                    if let Some(inf) = info.as_mut() {
                        inf.skipped_bytes += (nxt - pos) as i64;
                    }
                    pos = nxt;
                    continue;
                }
            }
        }
        let hdr: [u8; 4] = [hdr[0], hdr[1], hdr[2], hdr[3]];
        let version_bits = (hdr[1] >> 3) & 3;
        let layer_bits = (hdr[1] >> 1) & 3;
        let bitrate_idx = hdr[2] >> 4;
        let rate = hdr_hz(&hdr);
        let channels: usize = if hdr[3] & 0xC0 == 0xC0 { 1 } else { 2 };
        let version = match version_bits {
            3 => "1",
            2 => "2",
            0 => "2.5",
            _ => "?",
        };
        let spf: i64 = if version_bits == 3 { 1152 } else { 576 };
        if info.is_none() {
            info = Some(Mp3Info {
                sample_rate: rate,
                channels,
                mpeg_version: version,
                frames: 0,
                samples_per_frame: spf,
                frame_offsets: Vec::new(),
                bitrates_kbps: BTreeMap::new(),
                modes: BTreeMap::new(),
                joint_frames: 0,
                ms_frames: 0,
                intensity_frames: 0,
                crc_frames: 0,
                xing_present: false,
                encoder_delay: None,
                encoder_padding: None,
                fallback_reason: None,
                truncated_bytes: 0,
                skipped_bytes: 0,
            });
        }
        let inf = info.as_mut().unwrap();
        if layer_bits != 1 {
            let layer = match layer_bits {
                3 => "I",
                2 => "II",
                _ => "?",
            };
            inf.fallback_reason = Some(format!(
                "MPEG Layer {layer} is not owned (Layer III only)"
            ));
            // Frame length still computable; keep scanning.
        }
        if bitrate_idx == 0 {
            inf.fallback_reason =
                Some("free-format MP3 (bitrate index 0) is not owned".to_string());
            inf.frames += 1;
            offsets.push(pos);
            break; // frame length unknown; cannot scan further
        }
        let fb = hdr_frame_bytes(&hdr);
        if fb < 4 {
            break;
        }
        let fb = fb as usize;
        if pos + fb > n {
            inf.truncated_bytes = (n - pos) as i64;
            break;
        }
        if inf.frames != 0 && (rate != inf.sample_rate || channels != inf.channels) {
            inf.fallback_reason =
                Some("sample rate/channel change mid-file is not owned".to_string());
            break;
        }
        let mode = ((hdr[3] >> 6) & 3) as i64;
        *inf.modes.entry(mode).or_insert(0) += 1;
        let br = hdr_bitrate_kbps(&hdr);
        *inf.bitrates_kbps.entry(br).or_insert(0) += 1;
        if mode == 1 {
            inf.joint_frames += 1;
            if hdr[3] & 0x20 != 0 {
                inf.ms_frames += 1;
            }
            if hdr[3] & 0x10 != 0 {
                inf.intensity_frames += 1;
            }
        }
        if hdr[1] & 1 == 0 {
            inf.crc_frames += 1;
        }
        if inf.frames == 0 && layer_bits == 1 {
            // Borrow split: parse into a temp via raw fields.
            let frame = &data[pos..pos + fb];
            parse_xing_lame(frame, &hdr, inf);
        }
        inf.frames += 1;
        offsets.push(pos);
        pos += fb;
    }
    let mut info = info?;
    if info.frames == 0 {
        return None;
    }
    info.frame_offsets = offsets;
    if info.intensity_frames != 0 && info.fallback_reason.is_none() {
        info.fallback_reason = Some(format!(
            "intensity stereo in {} of {} frames is not owned \
             (untested path; never guessed)",
            info.intensity_frames, info.frames
        ));
    }
    Some(info)
}

// ---------------------------------------------------------------- DECODE

struct StreamDecoder {
    channels: usize,
    overlap: [[f64; 9 * 32]; 2],
    qmf: Vec<f64>, // 15*64
    reserv: Vec<u8>,
    stats: Mp3Stats,
}

impl StreamDecoder {
    fn new(info: &Mp3Info) -> Self {
        StreamDecoder {
            channels: info.channels,
            overlap: [[0.0; 9 * 32]; 2],
            qmf: vec![0.0; 15 * 64],
            reserv: Vec::new(),
            stats: Mp3Stats::default(),
        }
    }

    /// Interleaved native floats for one frame, or None when
    /// the reservoir is not yet primed.
    fn decode_frame(&mut self, hdr: &[u8], frame: &[u8]) -> Result<Option<Vec<f64>>, String> {
        let mut nch = self.channels;
        if hdr[3] & 0xC0 == 0xC0 {
            nch = 1;
        }
        if hdr[3] & 0xD0 == 0x50 {
            // joint + intensity bit
            return Err(
                "FALLBACK: intensity stereo frame encountered; not owned".to_string()
            );
        }
        let mut bs = Bs::new(&frame[4..]);
        if hdr[1] & 1 == 0 {
            bs.get(16); // CRC present; counted in scan, not verified
        }
        let (grs, main_data_begin) = match read_side_info(&mut bs, hdr) {
            Some(v) => v,
            None => {
                self.reserv = Vec::new();
                self.stats.skipped_frames_reservoir += 1;
                return Ok(None);
            }
        };
        self.stats.main_data_begin_sum += main_data_begin;
        self.stats.main_data_begin_max =
            self.stats.main_data_begin_max.max(main_data_begin);
        let frame_bytes = ((bs.limit - bs.pos) / 8) as usize;
        let bytes_have = (self.reserv.len() as i64).min(main_data_begin).max(0) as usize;
        let reserv_start = (self.reserv.len() as i64 - main_data_begin).max(0) as usize;
        let mut maindata: Vec<u8> =
            self.reserv[reserv_start..reserv_start + bytes_have].to_vec();
        let main_start = 4 + (bs.pos / 8) as usize;
        maindata.extend_from_slice(&frame[main_start..main_start + frame_bytes]);
        let success = self.reserv.len() as i64 >= main_data_begin;
        self.stats.reservoir_bytes_used_sum += bytes_have as i64;
        let mut mbs = Bs::new(&maindata);
        let mut ist_pos = [[0i64; 40]; 2];
        let mut pcm: Vec<f64> = Vec::new();
        let mpeg1 = hdr[1] & 8 != 0;
        let ngr = if mpeg1 { 2 } else { 1 };
        if success {
            for igr in 0..ngr {
                let mut grbuf = vec![0.0f64; 1152];
                for ch in 0..nch {
                    let gr = grs[igr * nch + ch].clone();
                    *self.stats.block_types.entry(gr.block_type).or_insert(0) += 1;
                    let limit = mbs.pos + gr.part23;
                    let scf = decode_scalefactors(hdr, &mut ist_pos[ch], &mut mbs, &gr, ch);
                    let hi = huffman(&mut grbuf, ch * 576, &mut mbs, &gr, &scf, limit);
                    if hi >= 0 {
                        self.stats.hi_counts[hi.min(575) as usize] += 1;
                    }
                }
                if hdr[3] & 0xE0 == 0x60 {
                    // joint MS stereo
                    for k in 0..576 {
                        let (a, b) = (grbuf[k], grbuf[k + 576]);
                        grbuf[k] = a + b;
                        grbuf[k + 576] = a - b;
                    }
                }
                let my_sr = ((hdr[2] >> 2) & 3) as i64
                    + ((((hdr[1] >> 3) & 1) + ((hdr[1] >> 4) & 1)) as i64) * 3;
                for ch in 0..nch {
                    let gr = grs[igr * nch + ch].clone();
                    let n_long_bands: usize =
                        ((if gr.mixed != 0 { 2 } else { 0 }) << (if my_sr == 2 { 1 } else { 0 }))
                            as usize;
                    let mut aa_bands: i64 = 31;
                    if gr.n_short != 0 {
                        aa_bands = n_long_bands as i64 - 1;
                        let sfb_tail = &gr.sfbtab[(gr.n_long as usize).min(gr.sfbtab.len())..];
                        reorder(&mut grbuf, ch * 576 + n_long_bands * 18, sfb_tail);
                    }
                    antialias(&mut grbuf, ch * 576, aa_bands);
                    // Split overlap borrow per channel.
                    let (ov0, ov1) = self.overlap.split_at_mut(1);
                    let overlap_ch: &mut [f64] = if ch == 0 { &mut ov0[0] } else { &mut ov1[0] };
                    imdct_gr(
                        &mut grbuf,
                        ch * 576,
                        overlap_ch,
                        0,
                        gr.block_type,
                        n_long_bands,
                    );
                    let mut base = ch * 576 + 18;
                    for _b in (0..32).step_by(2) {
                        for i in (1..18).step_by(2) {
                            grbuf[base + i] = -grbuf[base + i];
                        }
                        base += 36;
                    }
                }
                let mut granule_pcm = vec![0.0f64; 576 * nch];
                for ch in 0..nch {
                    dct_ii(&mut grbuf, ch * 576, 18);
                }
                let mut lins = self.qmf.clone();
                lins.extend(vec![0.0f64; 64 * 18]);
                for i in (0..18).step_by(2) {
                    synth(&grbuf, i, &mut granule_pcm, 32 * nch * i, nch, &mut lins, i * 64);
                }
                if nch == 1 {
                    for i in (0..15 * 64).step_by(2) {
                        self.qmf[i] = lins[18 * 64 + i];
                    }
                } else {
                    self.qmf = lins[18 * 64..18 * 64 + 15 * 64].to_vec();
                }
                pcm.extend_from_slice(&granule_pcm);
            }
            self.stats.frames_decoded += 1;
        } else {
            self.stats.skipped_frames_reservoir += 1;
        }
        let mut posb = ((mbs.pos + 7) / 8) as usize;
        let mut remains = maindata.len() as i64 - posb as i64;
        if remains > 511 {
            posb += (remains - 511) as usize;
            remains = 511;
        }
        self.reserv = if remains > 0 {
            maindata[posb..posb + remains as usize].to_vec()
        } else {
            Vec::new()
        };
        Ok(if success { Some(pcm) } else { None })
    }
}

/// DECODE at native rate/channels, interleaved floats,
/// delay-trimmed (Python iter_mp3_native + decode_mp3_native).
fn decode_native(data: &[u8], info: &Mp3Info) -> Result<(Vec<f64>, Mp3Stats), String> {
    let mut decoder = StreamDecoder::new(info);
    let skip = info.delay_trim_samples();
    let valid = info.valid_samples();
    let mut produced: i64 = 0; // valid samples/channel emitted
    let mut seen: i64 = 0; // decoded samples/channel before trim
    let nch = info.channels;
    let mut samples: Vec<f64> = Vec::new();
    for &offset in &info.frame_offsets {
        if produced >= valid {
            break;
        }
        let hdr = &data[offset..offset + 4];
        let fb = hdr_frame_bytes(hdr) as usize;
        let out = match decoder.decode_frame(hdr, &data[offset..offset + fb])? {
            Some(out) => out,
            // Reservoir not primed: the frame's samples are
            // still part of the timeline (silence; counted
            // in stats).
            None => vec![0.0; info.samples_per_frame as usize * nch],
        };
        let frames_here = (out.len() / nch) as i64;
        let start = (skip - seen).max(0);
        seen += frames_here;
        if start >= frames_here {
            continue;
        }
        let take = (frames_here - start).min(valid - produced);
        if take <= 0 {
            break;
        }
        produced += take;
        samples.extend_from_slice(
            &out[start as usize * nch..(start + take) as usize * nch],
        );
    }
    Ok((samples, decoder.stats))
}

// ---------------------------------------------------------------- JSON report
// Field names/order mirror decoder.py mp3_discards,
// mp3_probe_report and mp3.py Mp3Stats.report exactly.

fn round_to(x: f64, digits: i32) -> f64 {
    let scale = 10f64.powi(digits);
    (x * scale).round_ties_even() / scale
}

/// Python json.dumps float rendering: shortest repr, always
/// with a decimal point for integral floats.
fn py_float(x: f64) -> String {
    if !x.is_finite() {
        return "null".to_string();
    }
    let s = format!("{x}");
    if s.contains('.') || s.contains('e') || s.contains("inf") || s.contains("NaN") {
        s
    } else {
        format!("{s}.0")
    }
}

fn py_opt_float(x: Option<f64>) -> String {
    match x {
        Some(v) => py_float(v),
        None => "null".to_string(),
    }
}

fn json_escape(s: &str) -> String {
    let mut out = String::with_capacity(s.len() + 2);
    out.push('"');
    for c in s.chars() {
        match c {
            '"' => out.push_str("\\\""),
            '\\' => out.push_str("\\\\"),
            '\n' => out.push_str("\\n"),
            '\r' => out.push_str("\\r"),
            '\t' => out.push_str("\\t"),
            c if (c as u32) < 0x20 => out.push_str(&format!("\\u{:04x}", c as u32)),
            c => out.push(c),
        }
    }
    out.push('"');
    out
}

fn bitrate_histogram_json(info: &Mp3Info) -> String {
    let parts: Vec<String> = info
        .bitrates_kbps
        .iter()
        .map(|(k, v)| format!("\"{k}\": {v}"))
        .collect();
    format!("{{{}}}", parts.join(", "))
}

fn reservoir_json(stats: &Mp3Stats) -> String {
    format!(
        "{{\"mean_main_data_begin_bytes\": {}, \"max_main_data_begin_bytes\": {}, \
         \"mean_bytes_borrowed\": {}}}",
        py_float(round_to(
            stats.main_data_begin_sum as f64 / stats.frames_decoded.max(1) as f64,
            1
        )),
        stats.main_data_begin_max,
        py_float(round_to(
            stats.reservoir_bytes_used_sum as f64 / stats.frames_decoded.max(1) as f64,
            1
        ))
    )
}

fn block_types_json(stats: &Mp3Stats) -> String {
    let granules: i64 = stats.block_types.values().sum::<i64>().max(1);
    let name = |k: i64| match k {
        0 => "long".to_string(),
        1 => "start".to_string(),
        2 => "short".to_string(),
        3 => "stop".to_string(),
        other => other.to_string(),
    };
    let parts: Vec<String> = stats
        .block_types
        .iter()
        .map(|(k, v)| {
            format!(
                "{}: {{\"granules\": {}, \"share\": {}}}",
                json_escape(&name(*k)),
                v,
                py_float(round_to(*v as f64 / granules as f64, 4))
            )
        })
        .collect();
    format!("{{{}}}", parts.join(", "))
}

/// Mp3Stats.report(info) as JSON.
fn stats_report_json(info: &Mp3Info, stats: &Mp3Stats) -> String {
    let frames = info.frames.max(1) as f64;
    format!(
        "{{\"frames_decoded\": {}, \"skipped_frames_reservoir\": {}, \
         \"bitrate_mode\": {}, \"bitrate_histogram_kbps\": {}, \
         \"bandwidth_estimate_hz\": {{\"p50\": {}, \"p95\": {}, \"nyquist\": {}, \
         \"method\": {}}}, \
         \"joint_stereo\": {{\"joint_frame_share\": {}, \"ms_frame_share\": {}, \
         \"intensity_frame_share\": {}}}, \
         \"reservoir\": {}, \"block_types\": {}, \
         \"crc_frames\": {}, \"crc_verified\": false}}",
        stats.frames_decoded,
        stats.skipped_frames_reservoir,
        json_escape(info.bitrate_mode()),
        bitrate_histogram_json(info),
        py_opt_float(stats.bandwidth_hz(info, 0.50)),
        py_opt_float(stats.bandwidth_hz(info, 0.95)),
        py_float(info.sample_rate as f64 / 2.0),
        json_escape(
            "highest nonzero spectral line per granule; what the file contains, \
             not the container claim"
        ),
        py_float(round_to(info.joint_frames as f64 / frames, 4)),
        py_float(round_to(info.ms_frames as f64 / frames, 4)),
        py_float(round_to(info.intensity_frames as f64 / frames, 4)),
        reservoir_json(stats),
        block_types_json(stats),
        info.crc_frames,
    )
}

/// decoder.py mp3_discards(info, stats) as a JSON array.
fn discards_json(info: &Mp3Info, stats: &Mp3Stats) -> String {
    let frames = info.frames.max(1) as f64;
    let bitrate_detail = if info.bitrate_mode() == "CBR" {
        let br = info.bitrates_kbps.keys().next().copied().unwrap_or(0);
        format!("CBR {br} kbps")
    } else {
        let lo = info.bitrates_kbps.keys().next().copied().unwrap_or(0);
        let hi = info.bitrates_kbps.keys().next_back().copied().unwrap_or(0);
        format!("VBR {lo}-{hi} kbps")
    };
    let mut items: Vec<String> = vec![format!(
        "{{\"kind\": \"bitrate\", \"detail\": {}, \"histogram_kbps\": {}}}",
        json_escape(&bitrate_detail),
        bitrate_histogram_json(info)
    )];
    if info.joint_frames != 0 {
        items.push(format!(
            "{{\"kind\": \"joint-stereo\", \"detail\": {}, \
             \"joint_frame_share\": {}, \"ms_frame_share\": {}, \
             \"intensity_frame_share\": {}}}",
            json_escape(&format!(
                "encoder shared stereo information: {:.1}% joint frames, \
                 {:.1}% mid/side frames, {:.1}% intensity frames",
                info.joint_frames as f64 / frames * 100.0,
                info.ms_frames as f64 / frames * 100.0,
                info.intensity_frames as f64 / frames * 100.0
            )),
            py_float(round_to(info.joint_frames as f64 / frames, 4)),
            py_float(round_to(info.ms_frames as f64 / frames, 4)),
            py_float(round_to(info.intensity_frames as f64 / frames, 4))
        ));
    }
    if let (Some(delay), Some(padding)) = (info.encoder_delay, info.encoder_padding) {
        items.push(format!(
            "{{\"kind\": \"encoder-delay\", \"detail\": {}, \
             \"encoder_delay_samples\": {}, \"encoder_padding_samples\": {}, \
             \"trimmed_start_samples\": {}}}",
            json_escape(&format!(
                "Xing/LAME tag: encoder delay {delay} + padding {padding} \
                 samples/channel; trimmed {} at start (Xing frame + delay + \
                 529 decoder delay) to align with FFmpeg",
                info.delay_trim_samples()
            )),
            delay,
            padding,
            info.delay_trim_samples()
        ));
    } else {
        items.push(format!(
            "{{\"kind\": \"encoder-delay\", \"detail\": {}, \
             \"encoder_delay_samples\": null, \"trimmed_start_samples\": {}}}",
            json_escape(&format!(
                "no Xing/LAME delay tag: encoder/decoder delay not trimmed; \
                 output may be offset by the encoder delay (unknown, stated \
                 not guessed){}",
                if info.xing_present { "; Xing frame skipped" } else { "" }
            )),
            info.delay_trim_samples()
        ));
    }
    // stats is always present on the decode path.
    let bw_p50 = stats.bandwidth_hz(info, 0.50);
    let bw_p95 = stats.bandwidth_hz(info, 0.95);
    let nyquist = info.sample_rate as f64 / 2.0;
    let bw_p95_detail = match bw_p95 {
        Some(v) => py_float(v),
        None => "None".to_string(),
    };
    items.push(format!(
        "{{\"kind\": \"encoder-bandwidth\", \"detail\": {}, \
         \"bandwidth_p50_hz\": {}, \"bandwidth_p95_hz\": {}, \"nyquist_hz\": {}}}",
        json_escape(&format!(
            "highest spectral content p95 {bw_p95_detail} Hz of {} Hz Nyquist; \
             content above the encoder lowpass was discarded",
            py_float(nyquist)
        )),
        py_opt_float(bw_p50),
        py_opt_float(bw_p95),
        py_float(nyquist)
    ));
    let granules: i64 = stats.block_types.values().sum::<i64>().max(1);
    let name = |k: i64| match k {
        0 => "long".to_string(),
        1 => "start".to_string(),
        2 => "short".to_string(),
        3 => "stop".to_string(),
        other => other.to_string(),
    };
    let block_detail: Vec<String> = stats
        .block_types
        .iter()
        .map(|(k, v)| format!("{} {:.1}%", name(*k), *v as f64 / granules as f64 * 100.0))
        .collect();
    items.push(format!(
        "{{\"kind\": \"reservoir-and-blocks\", \"detail\": {}, \
         \"reservoir\": {}, \"block_types\": {}}}",
        json_escape(&format!(
            "encoder borrowed {} bytes/frame mean from previous frames \
             (bit reservoir); block types {}",
            py_float(round_to(
                stats.reservoir_bytes_used_sum as f64
                    / stats.frames_decoded.max(1) as f64,
                1
            )),
            block_detail.join(", ")
        )),
        reservoir_json(stats),
        block_types_json(stats)
    ));
    format!("[{}]", items.join(", "))
}

/// decoder.py mp3_probe_report(path, info, stats) as JSON.
fn report_json(info: &Mp3Info, stats: &Mp3Stats) -> String {
    format!(
        "{{\"decoder\": \"tinytunes-mp3\", \"format\": {}, \
         \"sample_rate_hz\": {}, \"channels\": {}, \"bits_per_sample\": null, \
         \"duration_sec\": {}, \"frames\": {}, \"discards\": {}, \
         \"exactness\": {}, \"mp3\": {}}}",
        json_escape(&info.format_name()),
        info.sample_rate,
        info.channels,
        py_float(round_to(info.duration_sec(), 6)),
        info.frames,
        discards_json(info, stats),
        json_escape(
            "lossy: samples reconstructed from MP3 frames, not the stored \
             original; judgement prototype measured SNR 116-123 dB vs FFmpeg \
             (float-rounding level); CRC counted, not verified"
        ),
        stats_report_json(info, stats)
    )
}
