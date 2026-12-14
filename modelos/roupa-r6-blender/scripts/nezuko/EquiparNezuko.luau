--!strict
-- Veste a roupa rosa da Nezuko (quimono + bambu) em um personagem R6.
-- Espera uma pasta/Model com as MeshParts abaixo, importadas dos .obj com o mesmo nome
-- e com o TextureID apontando para a textura indicada em cada uma.
-- Os offsets foram medidos no Blender: centro da peça menos centro do membro, em studs.
-- As peças com _Bones.fbx (mangas e saias) também podem ser importadas com bones para balançar (SmartBone).

local PECAS: { [string]: { membro: string, textura: string, offset: Vector3 } } = {
	Nezuko_Bambu = { membro = "Head", textura = "Nezuko_Bambu_Color.png", offset = Vector3.new(-0.0045, -0.1167, -0.6928) },
	Nezuko_Cordao = { membro = "Head", textura = "Nezuko_Bambu_Color.png", offset = Vector3.new(-0.0045, -0.1117, -0.024) },
	Nezuko_Quimono_Manga_Direita = { membro = "Right Arm", textura = "Nezuko_Roupa_Color.png", offset = Vector3.new(0.0702, 0.0914, 0) },
	Nezuko_Quimono_Manga_Esquerda = { membro = "Left Arm", textura = "Nezuko_Roupa_Color.png", offset = Vector3.new(-0.0702, 0.0914, 0) },
	Nezuko_Quimono_Saia_Direita = { membro = "Right Leg", textura = "Nezuko_Roupa_Color.png", offset = Vector3.new(0.0576, 0.3298, 0.0088) },
	Nezuko_Quimono_Saia_Esquerda = { membro = "Left Leg", textura = "Nezuko_Roupa_Color.png", offset = Vector3.new(-0.002, 0.3298, -0.0002) },
	Nezuko_Quimono_Torso = { membro = "Torso", textura = "Nezuko_Roupa_Color.png", offset = Vector3.new(0, -0.005, 0) },
}

local function equiparNezuko(personagem: Model, modelo: Instance): Model
	local roupa = Instance.new("Model")
	roupa.Name = "Nezuko"

	for nome, dados in PECAS do
		local origem = modelo:FindFirstChild(nome)
		local membro = personagem:FindFirstChild(dados.membro)
		if not (origem and origem:IsA("MeshPart") and membro and membro:IsA("BasePart")) then
			warn(`Nezuko: faltou {nome} ou {dados.membro}`)
			continue
		end

		local peca = origem:Clone()
		peca.Anchored = false
		peca.CanCollide = false
		peca.CanQuery = false
		peca.CanTouch = false
		peca.Massless = true
		peca.CFrame = membro.CFrame * CFrame.new(dados.offset)

		local solda = Instance.new("Weld")
		solda.Part0 = membro
		solda.Part1 = peca
		solda.C0 = CFrame.new(dados.offset)
		solda.Parent = peca

		peca.Parent = roupa
	end

	roupa.Parent = personagem
	return roupa
end

return equiparNezuko
