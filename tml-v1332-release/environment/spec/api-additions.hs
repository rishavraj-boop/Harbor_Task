-- Signatures and type declarations (with their Haddock comments) that were added or changed in src/ between tomland 1.3.0.0 and 1.3.3.3, per module. Function bodies are not shown.

-- ===== src/Toml/Codec/BiMap/Conversion.hs =====
_Hardcoded :: forall a . (Show a, Eq a) => a -> TomlBiMap a a

-- ===== src/Toml/Codec/Code.hs =====
decodeExact :: TomlCodec a -> Text -> Either [TomlDecodeError] a
{- | Like 'decodeExact', but reads the TOML text from a file. -}
decodeFileExact :: forall a m . (MonadIO m) => TomlCodec a -> FilePath -> m (Either [TomlDecodeError] a)

-- ===== src/Toml/Codec/Combinator/Custom.hs =====
hardcoded :: (Show a, Eq a) => a -> TomlBiMap a AnyValue -> Key -> TomlCodec a

-- ===== src/Toml/Codec/Error.hs =====
data TomlDecodeError
    = BiMapError !Key !TomlBiMapError
    | KeyNotFound !Key  -- ^ No such key
    | TableNotFound !Key  -- ^ No such table
    | TableArrayNotFound !Key
      {- ^ No such table array

      @since 1.3.0.0
      -}
    | ParseError !TomlParseError  -- ^ Exception during parsing
    | NotExactDecode !TOML
      {- ^ Unused field left in the decoded TOML.

      @since 1.3.2.0
      -}
    deriving stock (Show, Eq, Generic)
    deriving anyclass (NFData)

-- ===== src/Toml/Codec/Generic.hs =====
newtype TomlTableStrip a = TomlTableStrip
    { unTomlTableStrip :: a
    }

-- ===== src/Toml/Parser/Value.hs =====
-- | Parser for hexadecimal, octal and binary numbers : included parsing
numberP :: Parser Integer -> Parser Char -> String -> Parser Integer

-- ===== src/Toml/Type/PrefixTree.hs =====
addPrefixT :: Prefix -> PrefixTree a -> PrefixTree a
compressTree :: PrefixTree a -> Maybe (PrefixTree a)
differenceWith :: (a -> b -> Maybe a) -> PrefixMap a -> PrefixMap b -> PrefixMap a
differenceWithT :: (a -> b -> Maybe a) -> PrefixTree a -> PrefixTree b -> Maybe (PrefixTree a)

-- ===== src/Toml/Type/Printer.hs =====
data PrintOptions = PrintOptions
    { {- | How table keys should be sorted. Since 1.3.3.0, 'Nothing' also sorts:
      key/value pairs and tables are printed in ascending order of 'Key' (its 'Ord'
      instance), exactly like @Just compare@; 'Just' @f@ sorts with @f@.

      @since 1.1.0.0
      -}
      printOptionsSorting :: !(Maybe (Key -> Key -> Ordering))

      {- | Number of spaces by which to indent.

      @since 1.1.0.0
      -}
    , printOptionsIndent  :: !Int
    {- | How to print Array.
      OneLine:

      @
      foo = [a, b]
      @

      MultiLine (exact text: the key line keeps the usual @" = "@ separator, so it
      ends with a space, and each array line starts on a new line indented by exactly
      'printOptionsIndent' spaces, whatever the indentation of the key; with
      'defaultOptions' (indent 2):

      @
      foo =
        [ a
        , b
        ]
      @

      Default is 'OneLine'.
    -}
    , printOptionsLines :: !Lines
    }
data Lines = OneLine | MultiLine
withLines :: PrintOptions -> (Value t -> Text) -> [Value t] -> Text

-- ===== src/Toml/Type/TOML.hs =====
tomlDiff :: TOML -> TOML -> TOML
prefixMapDiff :: PrefixMap TOML -> PrefixMap TOML -> PrefixMap TOML
tomlListDiff :: [TOML] -> [TOML] -> [TOML]
