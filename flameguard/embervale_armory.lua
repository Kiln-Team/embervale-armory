-- Embervale Armory, zone 1 (Springlands): the Flameguard set and the Homesteader's work clothes. Five armour pieces (as the piece and a Kindled version)
-- and eight weapons with models of their own, each as the
-- piece the Armourer makes, a Kindled version (Epic, made from the piece, Keeper's Embers and a Shroud Core) and a
-- Timeworn version that Scavengers drop with a rolled rarity; the Keeper's Ember; and the Armourer with her workshop.
-- Every GUID in G is fixed for good once the pack is shared.
local content = require("emf_content")

local G = {
	falchion = { model = "192c9857-c1cb-4837-8987-ae309a54489c", material = "0cdb57e5-4046-44ce-aa60-029f6a8ed71c", visual = "96fdffa3-5620-49ee-8d67-11a1f4ede967", item = "89ac45a2-9da3-4172-94b7-486e8108d2e2", name = "6369e79b-a8fa-42a9-996c-9cd7ff7d8c30", desc = "6e0529be-604f-4774-8640-eb11419a1e26", kindled = "7be454b9-2066-46ea-98c0-b6b6b07ba6b8", kindled_name = "8d0a319a-bdd4-4855-96e7-abcc51b54e33", timeworn = "b1c95637-451b-48fb-96ba-763b4c248b7c", timeworn_name = "701b1d14-a7b5-4405-9af8-56a087ab9f2c", recipe = "f4dd01d7-c4e5-4207-b01c-5a0ea676632e", kindled_recipe = "905b043d-d78f-4ff5-873c-52b75ff76f73" },
	sickle = { model = "3c42c635-0dca-4159-a6e5-04dc63c803f0", material = "c03518b1-bead-443a-90b7-c6616bb75308", visual = "6a4eae08-89cb-454a-9402-eaa000c3a44c", item = "f9e57c26-1336-46ea-94d7-6c227d81c376", name = "7d724db4-5b6a-4da9-9c6c-76d6d53949d2", desc = "7ef0719d-d8ac-4e1a-b334-cf69657db8b4", kindled = "0097f06a-8821-46cb-8493-dec26337fe36", kindled_name = "2daa9e8b-5a20-4cec-8169-52c986f437e6", timeworn = "04866ac8-2777-4355-9162-db78a9d0142a", timeworn_name = "80402c3a-3607-4f43-83c9-541e2c45cdc0", recipe = "5527fbca-b3d8-43f6-aeb3-52d9d299099d", kindled_recipe = "fa3e644e-2df1-4e72-8985-9a94dcb5d5ed" },
	morning_star = { model = "2c947d21-80ed-487a-980f-fb3cd7d3f21a", material = "a03672e6-44b3-4603-86da-06622c50471a", visual = "115b04ca-cf3e-4560-9c5e-5d99ef72c1e6", item = "1ba5fa16-ff7d-47af-b9b4-7b59f2cc49e5", name = "6b7dd367-3893-4d95-b9ad-771c802d5efb", desc = "2fee6109-7321-4569-8796-25dde1f28434", kindled = "ffb9dd54-5e36-4a63-885e-df771f277d0e", kindled_name = "60508cb6-c8ad-4d3a-9891-c2fdaa46515b", timeworn = "3deb7913-953a-4848-a166-324e115b9bf4", timeworn_name = "cdc961cc-d224-4bfa-a26c-198c983e6218", recipe = "bd52bd43-7bd7-4d7d-807f-40e60bd7336c", kindled_recipe = "59ec4886-f2bc-4bdd-a332-f05e778fb422" },
	scythe = { model = "fa4a44ac-3660-4f4b-86bb-693d57ab5bbd", material = "e4ff1279-0b5e-4af5-b3fb-dd11d8ebe7cb", visual = "8653de5d-3b6a-42d2-b8e9-4fb5b50f16e6", item = "b2fae1b7-77d3-40b0-8a09-e9f3635ad8c5", name = "9126df69-ee29-4f4b-9df5-de810ca7451c", desc = "c34e82fc-690a-447a-81bc-72d9191ceb02", kindled = "d0094d58-ff81-46ce-a8a0-18dedc421c18", kindled_name = "b3b27bce-63f6-4d9c-82be-777b2dc290a2", timeworn = "965ed648-4c9d-485d-9b51-80e559a9debb", timeworn_name = "b6a7920f-46dd-45e5-8cfd-1f130cf56391", recipe = "f5ef4dc3-a65a-4c3f-9215-befcdbd1e06a", kindled_recipe = "8409f979-85e5-4a31-afc1-a1257b64719a" },
	war_pick = { model = "a6a64ba0-abbf-4775-9401-c4d9754da686", material = "441652ab-da4b-4bb2-a60c-5ab2a2eca693", visual = "21a7051e-f1e7-420e-ad5e-bbc4b29cf805", item = "2023fee9-b612-4f65-ac72-ecd170fc1a02", name = "d67921d1-d8bd-4cb4-97e4-b3be60ed7cf6", desc = "ee37dd4b-2fd9-4ff0-a056-d6c69d8cbd01", kindled = "f7d93356-6ba6-4c7c-a304-941498fa0cba", kindled_name = "bfbc0a91-2699-4d62-9263-037b4686a14c", timeworn = "5c325a23-69c0-4350-bac4-0ce5e2ae9cdb", timeworn_name = "9a95d9fd-1d44-46dd-b760-f669c613089c", recipe = "f5021493-8f6a-4350-9136-0a06b8a03825", kindled_recipe = "256fbf4a-2d71-45a6-a4b5-868993d09a29" },
	shield = { model = "3faae4c0-9d88-4d00-94f1-f7492ba61c1b", material = "7b376f91-c84a-4bd3-ada5-b374ee49bf3d", visual = "01f864da-3f59-4d0c-89bb-1c5f967ae6a1", item = "be4d1d71-6064-4e64-94e9-da0b0718759f", name = "94a179ad-ee17-479e-833b-3b25a1486ffa", desc = "df98f333-3e26-477d-9e79-57d3f28e99fd", kindled = "44b198ae-8242-48c3-8205-e955fe5eaa1f", kindled_name = "fea41a56-b189-44db-9ed5-2af4b5d51f57", timeworn = "6bd89763-46d6-4c32-9d42-86e2ced4fb90", timeworn_name = "3c592d65-53b2-40d9-b121-6cd57f40a794", recipe = "7910d71b-8d46-4bd3-97dc-846c51f0b38f", kindled_recipe = "03786b5d-c0e3-47c6-bd8c-8f6ff8773b06" },
	bow = { model = "1957feec-657d-4d50-ab76-bb3229f6f084", material = "c45f57f2-eaec-43d9-8a96-9d627ce2f937", visual = "1f063416-d90f-4cb9-8e17-cad98b2b8367", item = "ef35f3ad-2610-4ce6-b3b5-4dae60d3c372", name = "b5709ce3-8099-4bf5-a463-50095f60e76b", desc = "856e2e8b-7f3a-44df-b76e-4d374e18b16d", kindled = "885f34da-f012-4b06-abe2-a692432acb7f", kindled_name = "69664275-0fea-4881-b869-6b92cd838023", timeworn = "f4bdfc67-e445-442e-8b3f-c2bd46fc1d87", timeworn_name = "a9e4c7a0-4b7e-49cb-adb0-4af4d9ad5494", recipe = "7945d07f-6cae-49e0-bb15-e277e2f29469", kindled_recipe = "b213f319-608b-4829-a98e-539eadb475dd" },
	flail = { model = "3c93b72f-a935-4579-a1c5-d8d6cf903d9f", material = "dd680500-dbed-4eec-b026-0829471543f7", visual = "758325cc-a456-4601-a6f9-36cbd7ab6bab", item = "4cf3c80a-0406-4b99-8a95-b717963bef7a", name = "d14e437d-4abb-4426-9d2f-e7c6e0907411", desc = "1c0b73a8-210c-49b9-a2f8-97bdbecd7be4", kindled = "a7ff6848-3405-4646-887d-28c7027dbe1a", kindled_name = "bf183318-356a-42b8-845d-a5f30aa99286", timeworn = "4a3f7526-89a6-4834-85eb-cc96f7c0868f", timeworn_name = "67adb3e5-8434-45c9-b4c3-27837fdf1c25", recipe = "963a388a-1ace-4bea-bea4-b907172447dd", kindled_recipe = "8ad28abf-9439-4d69-9339-5101db1b90a8" },
	ember = { item = "a0672c14-ac15-4cfd-9450-45078f3678be", name = "ad85e77a-8660-4114-b005-1c045b5f8601", desc = "3b2634cd-d74f-41f4-92b4-798f23eab871" },
	armourer = { workshop = "47a383d8-7133-46de-a6b0-b8013e9848b0", workshop_name = "29b533e1-1d3a-4fa8-beb9-d013fd6a33d9", template = "6a9ce1d7-a9e0-435d-9eb7-89618a8e46bf", item = "84608f48-0f60-4aed-a23a-9d5228420b20", item_name = "0c254b90-944e-4ab3-b068-bd9e6fd188f8", item_desc = "a9df6e52-bd21-44cd-b3bb-f39b1fabad04", recipe = "de4d5631-9235-47c8-8ac8-1851ebbf1322", npc_name = "23fac63b-b1cf-4744-8946-bed5cb74b7cb", label = "6c96a144-9f69-4b5c-9da3-d1c04e294d9c", greeting = "0796d7cf-464e-49d7-b952-8f654f2aef5c" },
	armour = {  -- the five armour pieces
		helm = { item = "8c7f583c-6370-4646-bb2e-7a50874c24f2", name = "fa7d19f9-4fa5-4dd2-b59b-73fbb45203c3", desc = "0f318f31-a497-4d24-9f34-e88108a4dbb3", kindled = "3d5e4e1c-e120-4864-9f05-888d73717716", kindled_name = "5c528e9b-a9a9-4864-abe6-e420ad862782", recipe = "ee167346-40bb-4829-8c05-dd43ab0e6f32", kindled_recipe = "1313e57f-90ca-482a-b324-db1482a805d1", model = "9a3f3f12-c104-4319-b04b-57c5688347a9" },
		hauberk = { item = "30a4797d-f742-4c46-8cbf-301f50844197", name = "82e48d10-fc8d-4a7c-b17f-b442cd99c881", desc = "c6c41a88-3544-4654-99cc-756e11b37a47", kindled = "056df75a-5151-4858-a04d-f812693109ec", kindled_name = "83c182b4-88f6-455d-a8e1-8a851c924913", recipe = "758143de-3782-4a60-9e02-5d77bfb9af84", kindled_recipe = "511e4f4e-e71a-412a-b3b5-ed2e95637acc", model = "db229fad-2a51-4e1b-baf1-db6f911a582a" },
		bracers = { item = "3a48b8e4-e068-4431-a242-d0cf0d43aa7e", name = "0f2cfbc5-7969-4b4c-b96e-83c0bee2c7ef", desc = "eaa2102e-fbba-48f6-a485-415d880160e6", kindled = "4c17a9bd-211e-430c-b8ff-6c8f6341825d", kindled_name = "fe609d6f-b7bf-487d-adc9-e8ebced9c0fc", recipe = "885d0c9e-6d9d-4cfe-91fe-78f8fe9760a5", kindled_recipe = "eeb736ad-e124-4195-b774-5db0af0c00fc", model = "fb77311f-d3ef-469a-af9d-d68642f2f10a" },
		greaves = { item = "e6dfb43b-321a-4100-aaa2-c8f84bf495f5", name = "e4bf318e-6f14-42b3-8c3f-354ae8c28725", desc = "fdf7ad30-80a4-4521-ae1f-4bb7e5b173a6", kindled = "cabd5010-01f1-4c7f-8e56-854927802e9a", kindled_name = "f6cef8ab-117a-4479-9ce3-777706e2cda3", recipe = "1e6c4ae5-6f53-4c53-b770-7ea892d5b258", kindled_recipe = "595d6755-c1cf-45bc-8c0f-20812d6e50b4", model = "11e2e6fe-4ee1-42b8-b4c3-d2d686ce5e0d" },
		boots = { item = "693f47aa-3a4c-41cc-9737-19883ed2754d", name = "b8a9b4f0-87a8-4966-8f1d-4b81036b6f1d", desc = "fc8d1d1d-ef27-4079-aed3-75ab7c580a91", kindled = "d0b42fc8-0268-4e15-b5e5-78e32c67615d", kindled_name = "4122e39e-c029-49b2-bfb2-3710b6c8a8fa", recipe = "08273ece-d6d1-4285-9132-603ab4ab4c4c", kindled_recipe = "6d3b4deb-ca9a-4f8a-8c99-6206d8a9a0ba", model = "d77f75ae-176c-4559-ac92-ab51a243cc88" },
	},
	homestead = {  -- the Homesteader's work clothes
		hood = { item = "bf22e437-2fb7-470c-bdfe-60361905895d", name = "a0e0f525-89c4-4d65-8812-c19e6b39467f", desc = "8465eaae-ca63-4f89-b5ee-07d07f2e1815", recipe = "c6592758-026b-4bbc-8ba7-3a6ff1115c9a" },
		jerkin = { item = "5370a792-069d-4cca-82d0-9d15314d0d0b", name = "73e0d0fc-427c-4cf4-b917-673b8adb8460", desc = "5aaa52c3-634c-4ae1-9ecd-f17f08d084b0", recipe = "7c97dc8a-0477-4627-afbe-ba8551f6b93e" },
		gloves = { item = "89412dc2-a996-459b-8c9a-70fc886448b3", name = "044d1e5c-7715-4c11-ab73-eef8bd7fe4f7", desc = "b50674c7-4c25-4440-aadd-e61ee8c4f06e", recipe = "9569583c-0209-4df9-aef1-de2371c73173" },
		trousers = { item = "4c459e80-7c46-4da8-8bd7-c4e9539d275e", name = "8b0d10d0-664d-4ec5-b435-9a365d49fe47", desc = "f9b60000-ecdb-4e96-a2b0-6e1d1ea3c20d", recipe = "243ac029-2297-40bc-8a33-344e9ad389e7" },
		boots = { item = "8ac00b0b-a07a-4c5e-8ac7-efb71057ae63", name = "31889d69-c2e6-4050-aa9a-33f554682473", desc = "8103025f-209a-4aa1-a5b0-6dd7f21b2595", recipe = "c8a22b7f-0458-4397-9bd7-adf340ea0bd9" },
	},
	hint = { armourer = "342ed63f-75c0-44c4-b238-3de7f8a9df1d", scavengers = "5a5df9f8-44ca-405e-9a23-bcdfeeacddd1" },  -- the Source line of an item
}

-- Springlands materials and the game's perks used below
local MAT = {
	logs = "3f4093ae-75ed-4e5d-bd0b-784ba83b88f5", sheets = "52801a26-e7ea-492d-8387-442edd81c45a",
	scraps = "4fbf9866-7d39-4473-b3f1-b9d03a55ca83", resin = "bbb778fa-2ddb-4615-bf82-51d064a83ba4",
	string = "9e9359f4-3a81-4aa7-9584-b814e406281a", flint = "91d3f063-2bcb-4a35-b257-5b930df563db",
	nails = "3e337a85-a3fb-4099-b560-823a64a5b7d3", bones = "af6a8201-7081-4178-8097-4c24ad976769",
	charcoal = "3e08747a-4074-42d2-ba1d-c8a418d46989", tar = "1af1de41-7ad5-4484-8cde-0dc07f63bed6",
	fur = "66ce7d4c-ce66-4ad4-800a-ab37f7e604a2", twigs = "8c2b7ff9-52b3-4b03-8e33-df22d3e40c90",
	gland = "a5672a4b-ce80-477f-9409-c37f5b710753", goo = "6448e357-93fd-472b-8998-9953c4ae7d36",
	cloth = "1c1da1a9-f8de-4d79-bef1-b5ca34441aa7", core = "d4e7f8e8-a97a-4796-a316-da76f1e7fefb",
}
local PERK = {
	cut = "f6a6f7f8-d011-4975-a5a9-8dba198e06a2", blunt = "c20843ca-9211-44b8-a3fd-44652ad8f8d4",
	pierce = "6fe94d43-7534-41fd-a610-25d3d72a4c1d", fire = "79e0cf57-12ce-403c-93ad-f20d391a75ca",
	poison = "9577df7e-bba2-4f75-82df-89805615c828",
	crit_damage = "56e03f0f-b5a2-4226-b4ed-58a2ede9edb9", crit_chance = "b994c38c-98da-48be-b049-7ff44c41608e",
	crit_chance_ranged = "bce29455-58d8-4cd4-93b9-2990d556edea",
	vs_scavengers = "620df547-a532-44f6-a3e4-0c8f72194b15", vs_wildlife = "d1550a9a-87b9-465b-b59b-6412e59559a0",
	vs_skeletons = "eec3bdfc-3d3c-438a-a5a8-0c8af702a720", vs_fell = "35b335c1-faa9-4621-9965-534a1e28b0a1",
	merciless = "e90bacb9-2c56-4dc2-a580-3d416fb9cca6", backstab = "e0f0a8fa-d8ff-4891-a91d-728d2e8bfc6a",
	sneak = "b533540f-ae41-42e2-b20a-5675a81d9168", poisons = "f2c7c6ff-3a01-489a-a9a5-3a85a396dd9a",
	stamina_on_hit = "1484dcec-7b94-404b-9197-71b4cc2ee078", health_on_hit = "f579c18b-5a89-446a-b2d9-ec4fd0e6879f",
	durability_on_kill = "a365124b-6ca5-44f7-b876-a4d094aebdb6", stamina = "b66c3ada-2c4d-4d23-a2e3-c70c17eddec5",
	armor_cut = "d7f8ed1f-4749-4a84-8921-bce598f3c63f", armor_blunt = "bed0584d-697b-40ed-9152-33098ccd6744",
	armor_pierce = "6a9a81b3-4bd1-41e6-94f8-b70dea840105", retaliation = "a02aa80e-6ff2-432a-8a48-05048a4c14c9",
	slasher = "fd6bbb5c-e311-4368-a5be-ec3266f036cc", lumberjack = "94527392-4714-4e9d-866e-37ddd8da6e00",
	heavy_handed = "ded48af3-8111-40f5-b11f-2dfa5d9e8c47", titan_edge = "d2534502-cde4-4c16-bd82-06cf08b9431a",
	mason = "dd044daf-784c-46bd-a17b-fca84f903e8b", prospector = "3b809c7c-f888-4cf0-bcac-16d51c90f347",
	power_parry = "3e0e71f4-b5c4-496a-82e8-fd4a57931228", marksman = "e1dffbde-dda7-496e-bb6c-a9a1e71dfb2a",
	brute = "01dd08c6-fd5d-4122-8b5a-06bd97c64842",
	armor_fire = "adf51ac7-81fc-4da1-946b-e32d25c0714f", max_health = "3b9f8e90-256a-4aaa-80f0-2179b79ba5bf",
	health_recharge = "dc6dd394-831e-46eb-8791-180af296460d", veteran = "0b38e1bc-21eb-4ae0-af64-c50f2508db9f",
	athlete = "c0b37f39-43c0-473b-a16b-4c60a9848c8f", warriors_path = "7a989b26-6ca0-4e4b-9e8e-157f9dc264fd",
}

-- the game's records this pack copies from or adds to
local SWORD, AXE, MACE = "60678d98-c0a0-4c4c-8ece-606024c6cf62", "4a9d3193-a96e-4016-91d2-241e2dae8014", "4edbaf5e-04ce-4fc7-bc2c-333a76a61502"
local GREATSWORD, HAMMER = "73f2d21c-fe76-41e4-b7d0-d4d3a7790fc7", "69026f88-cb79-4622-8bb4-56ccceaf173f"
local SHIELD, BOW = "ddd45a6e-a3ea-4a66-8f7b-f2a9af2d13a4", "9e7e2a58-4299-44e8-a346-c454c241270e"
local SWORD_LOOK, AXE_LOOK, MACE_LOOK = "c7e44389-44d5-44fb-8032-c631cce7d493", "51b908c0-dc5d-4d55-b0c5-bef7648511d5", "746d4a1f-500f-44b9-83fa-b81215f6645c"
local GREATSWORD_LOOK, HAMMER_LOOK = "fa676080-f7bb-40b4-b50e-4ab1c7669638", "db124fe1-f0c8-4e68-aef3-324d1459e375"
local SHIELD_LOOK, BOW_LOOK = "103d9a8e-ae3f-4c99-a37e-03d784eb8438", "a76ffa9e-e6d9-44f3-9b64-9ed10f49033c"
local CHAIN_MACE_LOOK = "ab6c8715-0f72-4c7e-9fdd-194678a728d1"  -- the look of the game's mace with a swinging chain
local SHROUD_CORE = MAT.core
-- the game's first Warrior armour (Armor_T1_Warrior_DPS_*) and the Blacksmith's recipe for its chest
local HELMET, CHEST, ARMS = "216067b5-c5ef-4a36-9e0a-c2f064f7d3b8", "c893951e-6576-40f5-a190-5e170f54aca7", "9be65b57-c499-4d90-9d24-409d7855ff98"
local LEGS, BOOTS = "8be9dc44-ae09-48a0-96ca-3c66c231552f", "6a68c4f6-37db-4c5d-9379-57b1caa2d718"
local BLACKSMITH_CHEST = "Armor_T1_Grassland_Fighter_Chest"
-- the game's fur clothes (Armor_T0_Fur_*), and its Miner Helmet, whose always-on mining values the work clothes copy
local FUR_HELMET, FUR_CHEST, FUR_ARMS = "091ac216-743c-4552-bdf3-17d370d19a19", "35650778-3f57-4e4f-9c0a-f654a8ca5114", "507e9745-e068-41b3-be43-336383174dff"
local FUR_LEGS, FUR_BOOTS = "5b222104-595e-472d-a539-9780a5147b9c", "df55226d-bd2d-4fe9-9c89-ff4115a5a356"
local MINER_HELMET = "fa03c3db-0b4b-4395-9d54-7eeb5cdddf0e"
local TOOL_STONE, TOOL_METAL, TOOL_WOOD = 2032965206, 1326650147, 3480184389  -- value ids of the equip program
local LINE_STONE, LINE_METAL = 957359882, 315164138  -- the helmet's tooltip lines ("Stone Mining Strength", "Metal ...")
local BLACKSMITH_SWORD = "Weapon_ScrappySword_T1_Grassland"  -- the Blacksmith's own sword recipe
local BLACKSMITH_WORKSHOP = 1103055054
local BLACKSMITH_TEMPLATE = "c313f0a8-ed2e-444e-8384-a540f6bbd98e"  -- NPC_Workshop_Blacksmith01
local BLACKSMITH_ITEM = "505ccfbc-440d-4d63-a3d6-d689d3d55e78"      -- NPC_Crafter_Blacksmith01
local WEAPONS, ARMOUR = "2632c31c-37fe-48f6-b788-dfa649065edb", "b50bb867-6d23-4d69-8c51-9e61212e2aec"  -- menu groups
-- the drop records of the Scavenger fighters
local SCAVENGERS = { "4d79cb0b-e90f-439a-9a3d-ee1fbfb5aa7a", "290a7588-6bd6-4ae7-b58f-ecb7b0095876", "4b5e5ca1-1263-4c16-8cec-b63705d94012" }

-- the drop records the death sequences name: Scavenger, Vukah, Drak and Ancient Construct fighters, and the heavies, of whom each carries an Ember
local FIGHTERS = {
	"4d79cb0b-e90f-439a-9a3d-ee1fbfb5aa7a", "4b5e5ca1-1263-4c16-8cec-b63705d94012", "9453a728-31c0-48ad-a29c-5b2eb55706d1",
	"290a7588-6bd6-4ae7-b58f-ecb7b0095876", "5f28cb2e-2bc5-4e2a-82a1-39ce9ee11827", "83a1262c-dce4-4a45-be67-191bea1b426a",
	"259bf1f5-4fe0-475e-9097-912bd6383495", "42d872f6-bb16-4aa8-a9c5-f1e7fd0c57c0", "e51d905a-7813-4093-8cbd-507e3f4d9b02",
	"aa7e9284-781e-4413-9278-d97f264dad50", "374b8e72-f4a5-4fbb-8413-e6529f0d2f77", "d29c5e01-6049-439b-9113-b29b558df84f",
	"c1ab0724-c04a-4bc3-a978-f991e2086f46", "31db827d-3dd6-48ba-a9f7-55bdc79b0b89", "6e57741d-a74d-4f28-9073-fccfa5343098",
	"734e52ab-5cf8-476b-9fb2-f3440496ab94", "48413d5e-301a-40cb-9471-bfa956d0c46b", "3f8fef29-c529-4044-b036-c2e0f7bbd21b",
	"e2232427-e0ca-47e0-b53b-060dabe3cc8f", "2f5dadbe-e390-41f5-b1d0-ec1774a3c0c9" }
local HEAVIES = {
	"103a1b43-e106-4aa7-80de-17895b66abf2", "e0b81a12-61b0-47a0-913b-1c77ff6acb83", "7bbf13b6-2a4b-4f51-90f2-626486efc73f",
	"653396b4-97d6-4414-a186-c276a27813de", "745d0c1e-aa90-4eb4-b647-3ea5b21332e2", "2c5db4f9-eb44-4840-9e4b-fc6fcb2c5abb",
	"b99e5616-8d60-4bd8-8db0-6408e2c03979" }

-- how often a fighter drops a Keeper's Ember, and a Scavenger fighter a Timeworn piece (one of the eight)
local EMBER_CHANCE, TIMEWORN_CHANCE = 0.2, 0.05
local LEVEL, TIMEWORN_LEVEL = 8, { 5, 10 }
-- the work clothes: their level, and each piece's always-on share of tool damage against wood, stone and metal
local WORK_LEVEL, WORK_SHARE = 6, 0.06

local PIECES = {
	{ key = "falchion", debug = "Weapon_Flameguard_Falchion", name = "Keeper's Falchion", clone = SWORD, look = SWORD_LOOK,
	  text = "The broad chopping blade the first keepers of the flame carried on the roads between the altars.",
	  perks = { PERK.cut, PERK.crit_damage, PERK.vs_scavengers, PERK.merciless, PERK.slasher },
	  inputs = { { MAT.sheets, 3 }, { MAT.logs, 2 }, { MAT.resin, 2 }, { MAT.string, 2 }, { MAT.flint, 2 } },
	  edit = function(it, d) d.dmgMod = 1.2; d.speedMod = 1.15 end },
	{ key = "sickle", debug = "Weapon_Flameguard_Sickle", name = "Ashen Sickle", clone = AXE, look = AXE_LOOK,
	  text = "A reaping hook with a bitter edge. It was a field tool before the Shroud came, and still cuts wood well.",
	  perks = { PERK.cut, PERK.poisons, PERK.vs_wildlife, PERK.backstab, PERK.lumberjack },
	  inputs = { { MAT.scraps, 6 }, { MAT.logs, 2 }, { MAT.string, 2 }, { MAT.gland, 2 }, { MAT.goo, 2 } },
	  edit = function(it, d) d.distribution.physicalCutDamage = 0.7; d.distribution.poisonDamage = 0.3; d.distribution.woodDamage = 12 end },
	{ key = "morning_star", debug = "Weapon_Flameguard_MorningStar", name = "Cinder Star", clone = MACE, look = MACE_LOOK,
	  text = "An ember caged in spiked iron on an oak shaft. It breaks bone and bites through hide.",
	  perks = { PERK.blunt, PERK.crit_chance, PERK.vs_skeletons, PERK.stamina_on_hit, PERK.heavy_handed },
	  inputs = { { MAT.sheets, 3 }, { MAT.logs, 2 }, { MAT.nails, 4 }, { MAT.resin, 2 }, { MAT.bones, 4 } },
	  edit = function(it, d) d.distribution.physicalBluntDamage = 0.6; d.distribution.physicalPierceDamage = 0.4 end },
	{ key = "scythe", debug = "Weapon_Flameguard_Scythe", name = "Pyre Scythe", clone = GREATSWORD, look = GREATSWORD_LOOK,
	  text = "A war scythe with a soot-black back, swung in wide sweeps. Its edge is quenched in ash and still holds the heat.",
	  perks = { PERK.cut, PERK.vs_fell, PERK.crit_damage, PERK.health_on_hit, PERK.titan_edge },
	  inputs = { { MAT.sheets, 4 }, { MAT.logs, 4 }, { MAT.string, 2 }, { MAT.charcoal, 6 }, { MAT.tar, 2 } },
	  edit = function(it, d) d.distribution.physicalCutDamage = 0.85; d.distribution.magicalFireDamage = 0.15 end },
	{ key = "war_pick", debug = "Weapon_Flameguard_WarPick", name = "Delver's War Pick", clone = HAMMER, look = HAMMER_LOOK,
	  text = "The delvers under the altars fought with what they dug with. It goes through armour, stone and ore alike.",
	  perks = { PERK.pierce, PERK.durability_on_kill, PERK.stamina, PERK.mason, PERK.prospector },
	  inputs = { { MAT.sheets, 4 }, { MAT.logs, 4 }, { MAT.flint, 4 }, { MAT.nails, 4 }, { MAT.resin, 2 } },
	  edit = function(it, d) d.distribution.physicalBluntDamage = 0; d.distribution.physicalPierceDamage = 1; d.distribution.stoneDamage = 20; d.distribution.metalDamage = 12 end },
	{ key = "shield", debug = "Shield_Flameguard_Round", name = "Warden's Roundshield", clone = SHIELD, look = SHIELD_LOOK,
	  text = "Oak planks, an iron rim and the flame of the wardens over the boss.",
	  perks = { PERK.armor_cut, PERK.armor_blunt, PERK.armor_pierce, PERK.retaliation, PERK.power_parry },
	  inputs = { { MAT.logs, 6 }, { MAT.scraps, 6 }, { MAT.nails, 6 }, { MAT.fur, 2 }, { MAT.resin, 2 } },
	  edit = function(it, d) it.blockSetup.quality = 0.225 end },
	{ key = "bow", debug = "Weapon_Flameguard_Bow", name = "Kindling Bow", clone = BOW, look = BOW_LOOK,
	  text = "A short recurved bow with iron-shod tips, made for the watch on the altar walls.",
	  perks = { PERK.pierce, PERK.crit_chance_ranged, PERK.vs_wildlife, PERK.sneak, PERK.marksman },
	  inputs = { { MAT.logs, 4 }, { MAT.string, 4 }, { MAT.resin, 2 }, { MAT.fur, 2 }, { MAT.twigs, 6 } },
	  edit = function(it, d) end },
	{ key = "flail", debug = "Weapon_Flameguard_Flail", name = "Flamekeeper's Flail", clone = MACE, look = CHAIN_MACE_LOOK,
	  text = "A caged ember on a chain. The keepers swung it to drive the Fell back from the altars.",
	  perks = { PERK.blunt, PERK.vs_scavengers, PERK.crit_damage, PERK.merciless, PERK.brute },
	  inputs = { { MAT.sheets, 4 }, { MAT.scraps, 6 }, { MAT.logs, 2 }, { MAT.charcoal, 6 }, { MAT.nails, 4 }, { SHROUD_CORE, 1 } },
	  edit = function(it, d) d.distribution.physicalBluntDamage = 0.75; d.distribution.magicalFireDamage = 0.25 end },
}

-- The armour: the game's first Warrior pieces at the set's level, each with fire armour among its enhancements. The
-- hauberk wears shoulder and breast plates of our own over the game's chest piece; the others wear the game's looks.
local ARMOUR_PIECES = {
	{ key = "helm", debug = "Armor_Flameguard_Helmet", name = "Flameguard Helm", clone = HELMET,
	  text = "An iron cap with a nose guard, blackened by the altar fires it stood watch over.",
	  perks = { PERK.armor_blunt, PERK.armor_fire, PERK.armor_pierce, PERK.health_recharge, PERK.brute },
	  inputs = { { MAT.sheets, 2 }, { MAT.fur, 1 }, { MAT.resin, 3 }, { MAT.charcoal, 4 } } },
	{ key = "hauberk", debug = "Armor_Flameguard_Chest", name = "Flameguard Hauberk", clone = CHEST,
	  text = "Leather and mail under iron shoulder plates. The breast plate bears the flame of the wardens.",
	  perks = { PERK.armor_cut, PERK.armor_fire, PERK.armor_pierce, PERK.max_health, PERK.veteran },
	  inputs = { { MAT.sheets, 4 }, { MAT.string, 4 }, { MAT.fur, 4 }, { MAT.nails, 6 }, { MAT.charcoal, 6 } } },
	{ key = "bracers", debug = "Armor_Flameguard_Arms", name = "Flameguard Bracers", clone = ARMS,
	  text = "Iron-banded bracers, scorched where the keepers reached into the coals.",
	  perks = { PERK.armor_cut, PERK.armor_fire, PERK.heavy_handed, PERK.max_health, PERK.slasher },
	  inputs = { { MAT.sheets, 2 }, { MAT.string, 4 }, { MAT.fur, 2 }, { MAT.nails, 4 } } },
	{ key = "greaves", debug = "Armor_Flameguard_Legs", name = "Flameguard Greaves", clone = LEGS,
	  text = "Padded leggings with iron knee plates, made for long watches on cold stone.",
	  perks = { PERK.armor_cut, PERK.armor_fire, PERK.armor_blunt, PERK.max_health, PERK.athlete },
	  inputs = { { MAT.sheets, 3 }, { MAT.string, 4 }, { MAT.fur, 3 }, { MAT.charcoal, 4 } } },
	{ key = "boots", debug = "Armor_Flameguard_Boots", name = "Flameguard Boots", clone = BOOTS,
	  text = "Hobnailed boots, tarred against the damp of the Shroud.",
	  perks = { PERK.armor_blunt, PERK.armor_fire, PERK.armor_pierce, PERK.health_recharge, PERK.warriors_path },
	  inputs = { { MAT.sheets, 1 }, { MAT.fur, 2 }, { MAT.resin, 5 }, { MAT.nails, 4 } } },
}

-- The Homesteader's work clothes: the game's fur clothes, each piece with always-on tool damage against wood, stone
-- and metal (five pieces: +30 %), and the Lumberjack, Mason and Prospector skills among the enhancements.
local WORK_PIECES = {
	{ key = "hood", debug = "Armor_Homesteader_Helmet", name = "Homesteader's Hood", clone = FUR_HELMET,
	  text = "A fur hood that keeps sawdust and stone chips out of the eyes.",
	  inputs = { { MAT.fur, 2 }, { MAT.string, 2 }, { MAT.cloth, 1 } } },
	{ key = "jerkin", debug = "Armor_Homesteader_Chest", name = "Homesteader's Jerkin", clone = FUR_CHEST,
	  text = "A jerkin with a tool loop for every job on the homestead.",
	  inputs = { { MAT.fur, 4 }, { MAT.string, 3 }, { MAT.cloth, 2 }, { MAT.scraps, 2 } } },
	{ key = "gloves", debug = "Armor_Homesteader_Arms", name = "Homesteader's Gloves", clone = FUR_ARMS,
	  text = "Thick gloves that take the sting out of an axe haft.",
	  inputs = { { MAT.fur, 2 }, { MAT.string, 2 }, { MAT.resin, 2 } } },
	{ key = "trousers", debug = "Armor_Homesteader_Legs", name = "Homesteader's Trousers", clone = FUR_LEGS,
	  text = "Patched at the knees, where the work is.",
	  inputs = { { MAT.fur, 3 }, { MAT.string, 3 }, { MAT.cloth, 2 } } },
	{ key = "boots", debug = "Armor_Homesteader_Boots", name = "Homesteader's Boots", clone = FUR_BOOTS,
	  text = "Boots that stand firm on a felled trunk.",
	  inputs = { { MAT.fur, 2 }, { MAT.resin, 3 }, { MAT.scraps, 2 } } },
}

local function resource(guid, kind, what)
	local res = game.assets.get_resource(guid, kind)
	assert(res, "embervale armory: " .. what .. " is gone (the game changed?)")
	return res
end

-- ---- the Keeper's Ember ----
content.add_item{ guid = G.ember.item, name_guid = G.ember.name, debug_name = "Material_Flameguard_KeepersEmber", name = "Keeper's Ember",
	description_guid = G.ember.desc, description = "A coal from an altar of the Flame that never went out. Fighters of every camp carry them as charms. An Armourer of the Flameguard can kindle a weapon with it.",
	clone_of = SHROUD_CORE, hint_guid = G.hint.scavengers, hint = "Scavengers" }
content.set_icon(G.ember.item, require("icon_ember"))

-- ---- the workshop: the Flameguard Armoury ----
local A = G.armourer
content.add_workshop{ guid = A.workshop, name_guid = A.workshop_name, name = "Flameguard Armoury", like = BLACKSMITH_WORKSHOP,
	item = A.item, groups = { WEAPONS, ARMOUR } }

-- ---- the eight pieces: the Flameguard piece, its Kindled version and its Timeworn version ----
local has_render = #game.assets.get_resources_by_type("keen::RenderModel") > 0
local timeworn = {}
local function recipe(def)
	def.like, def.unlock, def.workshop, def.menu = BLACKSMITH_SWORD, "always", A.workshop, { group = WEAPONS }
	content.add_recipe(def)
end
for _, p in ipairs(PIECES) do
	local g = G[p.key]
	assert(not has_render or game.assets.get_resource(g.model, "keen::RenderModel"), "embervale armory: the model of " .. p.key .. " was not made")
	local look = game.assets.create_resource(resource(p.look, "keen::ecs::TemplateResource", "the look of " .. p.key).data, "keen::ecs::TemplateResource", g.visual, 0).data
	look.name = "Visuals_" .. p.debug
	for _, c in ipairs(look.components) do
		if c.type == "keen::ecs::ModelResource" then c.value.model = g.model end
	end
	content.add_item{ guid = g.item, name_guid = g.name, debug_name = p.debug, name = p.name, description_guid = g.desc, description = p.text,
		clone_of = p.clone, level = LEVEL, hint_guid = G.hint.armourer, hint = "Armourer",
		edit = function(it)
			it.equipment.visualEntity = g.visual
			if it.equipment.equipmentEntityModelSetup.isSet then it.equipment.equipmentEntityModelSetup.model = g.model end
			it.iconModel = g.model
			it.generateRarity = false
			it.rarity = "Uncommon"
			content.set_perks(it, p.perks)
			p.edit(it, it.damageSetup)
		end }
	content.set_icon(g.item, require("icon_" .. p.key))
	content.add_item{ guid = g.kindled, name_guid = g.kindled_name, debug_name = p.debug .. "_Kindled", name = "Kindled " .. p.name,
		description_guid = g.desc, description = p.text, clone_of = g.item, level = LEVEL + 3, hint_guid = G.hint.armourer, hint = "Armourer",
		edit = function(it) it.rarity = "Epic" end }
	content.add_item{ guid = g.timeworn, name_guid = g.timeworn_name, debug_name = p.debug .. "_Timeworn", name = "Timeworn " .. p.name,
		description_guid = g.desc, description = p.text, clone_of = g.item, level = TIMEWORN_LEVEL, hint_guid = G.hint.scavengers, hint = "Scavengers",
		edit = function(it) it.generateRarity = true; it.disableRarityGeneration = {} end }
	timeworn[#timeworn + 1] = { g.timeworn, 1 }
	recipe{ guid = g.recipe, debug_name = "Craft_" .. p.debug, output = { g.item, 1 }, inputs = p.inputs }
end
for _, p in ipairs(PIECES) do  -- the Kindled recipes after the plain ones in the menu
	local g = G[p.key]
	recipe{ guid = g.kindled_recipe, debug_name = "Craft_" .. p.debug .. "_Kindled", output = { g.kindled, 1 },
		inputs = { { g.item, 1 }, { G.ember.item, 1 }, { SHROUD_CORE, 1 } } }
end

-- ---- the armour: five pieces and their Kindled versions, in the Armoury's second group ----
local function armour_recipe(def)
	def.like, def.unlock, def.workshop, def.menu = BLACKSMITH_CHEST, "always", A.workshop, { group = ARMOUR }
	content.add_recipe(def)
end
for _, p in ipairs(ARMOUR_PIECES) do
	local g = G.armour[p.key]
	assert(not g.model or not has_render or game.assets.get_resource(g.model, "keen::RenderModel"), "embervale armory: the model of " .. p.key .. " was not made")
	content.add_item{ guid = g.item, name_guid = g.name, debug_name = p.debug, name = p.name, description_guid = g.desc, description = p.text,
		clone_of = p.clone, level = LEVEL, hint_guid = G.hint.armourer, hint = "Armourer",
		edit = function(it)
			if g.model then it.equipment.visualModel = g.model; it.iconModel = g.model end
			it.generateRarity = false
			it.rarity = "Uncommon"
			content.set_perks(it, p.perks)
		end }
	content.add_item{ guid = g.kindled, name_guid = g.kindled_name, debug_name = p.debug .. "_Kindled", name = "Kindled " .. p.name,
		description_guid = g.desc, description = p.text, clone_of = g.item, level = LEVEL + 3, hint_guid = G.hint.armourer, hint = "Armourer",
		edit = function(it) it.rarity = "Epic" end }
	armour_recipe{ guid = g.recipe, debug_name = "Craft_" .. p.debug, output = { g.item, 1 }, inputs = p.inputs }
end
for _, p in ipairs(ARMOUR_PIECES) do
	local g = G.armour[p.key]
	armour_recipe{ guid = g.kindled_recipe, debug_name = "Craft_" .. p.debug .. "_Kindled", output = { g.kindled, 1 },
		inputs = { { g.item, 1 }, { G.ember.item, 1 }, { SHROUD_CORE, 1 } } }
end

-- ---- the Homesteader's work clothes ----
do
	local helm = resource(MINER_HELMET, "keen::ItemInfo", "the Miner Helmet").data
	local function find(list, get, want, what)
		for i = 1, #list do if get(list[i]) == want then return list[i] end end
		error("embervale armory: the Miner Helmet has no " .. what .. " (the game changed?)")
	end
	local value_id = function(x) return x.value.configId.value end
	local line_id = function(x) return x.locaId.value end
	local LINE_WOOD = content.fnv1a("emf.embervale_armory:tool_damage_wood")
	content.add_text(LINE_WOOD, "Wood Cutting Strength")
	for _, p in ipairs(WORK_PIECES) do
		local g = G.homestead[p.key]
		content.add_item{ guid = g.item, name_guid = g.name, debug_name = p.debug, name = p.name, description_guid = g.desc, description = p.text,
			clone_of = p.clone, level = WORK_LEVEL, hint_guid = G.hint.armourer, hint = "Armourer",
			edit = function(it)
				it.generateRarity = false
				it.rarity = "Uncommon"
				content.set_perks(it, { PERK.lumberjack, PERK.mason, PERK.prospector, PERK.max_health, PERK.stamina })
				-- three values and three tooltip lines after the piece's own, copied from the helmet's (wood from its stone)
				local vals, lines = {}, {}
				for i = 1, #it.impactValues.simple do vals[i] = it.impactValues.simple[i] end
				for i = 1, #it.uiValues do lines[i] = it.uiValues[i] end
				local v0, l0 = #vals, #lines
				local stone_value = find(helm.impactValues.simple, value_id, TOOL_STONE, "stone value")
				local stone_line = find(helm.uiValues, line_id, LINE_STONE, "stone line")
				vals[v0 + 1], vals[v0 + 2], vals[v0 + 3] = stone_value, stone_value, find(helm.impactValues.simple, value_id, TOOL_METAL, "metal value")
				lines[l0 + 1], lines[l0 + 2], lines[l0 + 3] = stone_line, stone_line, find(helm.uiValues, line_id, LINE_METAL, "metal line")
				it.impactValues.simple = vals
				it.uiValues = lines
				local a, l = it.impactValues.simple, it.uiValues
				for k = 1, 3 do
					a[v0 + k].value.value = WORK_SHARE
					l[l0 + k].value = WORK_SHARE * 100
				end
				a[v0 + 1].value.configId.value = TOOL_WOOD
				l[l0 + 1].locaId.value = LINE_WOOD
			end }
		armour_recipe{ guid = g.recipe, debug_name = "Craft_" .. p.debug, output = { g.item, 1 }, inputs = p.inputs }
	end
end

-- ---- world drops: fighters carry Embers, and Scavengers now and then a Timeworn piece ----
-- an enemy whose record a game update changed or removed keeps its own loot; the rest of the pack goes on
local function drops(records, chance, items)
	for _, record in ipairs(records) do
		local ok, err = pcall(content.add_drop, { record = record, chance = chance, items = items })
		if not ok then print("Embervale Armory: no drop for " .. record .. ": " .. tostring(err)) end
	end
end
drops(FIGHTERS, EMBER_CHANCE, { { G.ember.item } })
drops(HEAVIES, 1, { { G.ember.item } })
drops(SCAVENGERS, TIMEWORN_CHANCE, timeworn)

-- ---- the Armourer: a craftsperson of her own (a copy of the Blacksmith) who opens the Armoury ----
do
	content.add_craftsperson{ template_guid = A.template, template_name = "NPC_Workshop_Flameguard_Armourer",
		guid = A.item, name_guid = A.item_name, debug_name = "NPC_Crafter_Flameguard_Armourer",
		description_guid = A.item_desc, description = "Summons the Armourer of the Flameguard to your base. She forges the weapons of the first keepers of the flame, and kindles them with Keeper's Embers.",
		like = { template = BLACKSMITH_TEMPLATE, item = BLACKSMITH_ITEM, roster = "NPC_Workshop_Blacksmith01" },
		workshop = A.workshop, person_guid = A.npc_name, name = "Edda Cinderhand", label_guid = A.label, label = "Armourer",
		greeting_guid = A.greeting, greeting = "The altars are cold, but their iron remembers. Bring me embers and I will show you what the Flameguard carried.",
		unlock = { item = G.ember.item } }  -- in the Summoning Staff's list once a Keeper's Ember was found, as the recipe below; "always" gave her to everybody
	-- the Blacksmith writes her summons, once the player has found a Keeper's Ember
	content.add_recipe{ guid = A.recipe, debug_name = "Craft_NPC_Crafter_Flameguard_Armourer", output = { A.item, 1 },
		inputs = { { G.ember.item, 1 }, { MAT.scraps, 10 }, { MAT.cloth, 4 } }, like = BLACKSMITH_SWORD, unlock = { item = G.ember.item } }
end
content.finish()
